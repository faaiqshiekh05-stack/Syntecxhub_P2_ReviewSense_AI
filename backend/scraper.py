import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup
import time
import random
import re
from urllib.parse import urlparse

# ─────────────────────────────────────────
# Rotate user-agents to reduce blocking
# ─────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

def get_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Referer": "https://www.google.com/",
        "Cache-Control": "no-cache",
    }

def get_session():
    session = requests.Session()
    retry = Retry(
        total=4,
        backoff_factor=1.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://",  adapter)
    session.headers.update(get_headers())
    return session

# ─────────────────────────────────────────
# Platform detection
# ─────────────────────────────────────────
def detect_platform(url):
    url_lower = url.lower()
    if "amazon" in url_lower:       return "amazon"
    elif "daraz" in url_lower:      return "daraz"
    elif "aliexpress" in url_lower: return "aliexpress"
    elif "noon.com" in url_lower:   return "noon"
    elif "flipkart" in url_lower:   return "flipkart"
    elif "ebay" in url_lower:       return "ebay"
    else:                           return "generic"

def get_domain(url):
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.replace("www.", "")
        return domain.split(".")[0].capitalize()
    except:
        return "Online Store"

# ─────────────────────────────────────────
# Category page detection
# ─────────────────────────────────────────
def is_category_page(url):
    category_patterns = [
        r'\?spm=.*cate', r'/[a-z-]+/\?', r'category',
        r'search', r'listing', r'catalog', r'c=\d+', r'cat=\d+'
    ]
    for pattern in category_patterns:
        if re.search(pattern, url, re.IGNORECASE):
            return True
    if "daraz" in url.lower() and "/products/" not in url.lower():
        return True
    return False

# ─────────────────────────────────────────
# ✅ FIXED: Extract product name from page
# ─────────────────────────────────────────
def extract_product_name(soup, platform):
    """
    Extract the actual product title — NOT the shop/seller name.
    Platform-specific selectors tried first, then generic fallbacks.
    """

    # ── DARAZ specific selectors (ordered by reliability) ──
    if platform == "daraz":
        daraz_selectors = [
            # Most reliable: pdp module title
            ("span",   {"class": "pdp-mod-product-badge-title"}),
            ("h1",     {"class": "pdp-mod-product-badge-title"}),
            # Secondary: pdp-name span
            ("span",   {"class": "pdp-name"}),
            ("h1",     {"class": "pdp-name"}),
            # Title containers
            ("div",    {"class": "pdp-product-title"}),
            ("span",   {"class": "title-content"}),
            # Breadcrumb last item (usually product name)
            ("li",     {"class": "breadcrumb-item-last"}),
            # JSON-LD structured data fallback
        ]
        for tag, attrs in daraz_selectors:
            el = soup.find(tag, attrs)
            if el:
                text = el.get_text(strip=True)
                # Make sure it's not a shop/seller name
                if text and len(text) > 8 and not _is_seller_name(text, soup):
                    print(f"[Daraz] Product name found via {attrs}: {text[:60]}")
                    return text.strip()[:100]

        # ── Try JSON-LD structured data ──
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                import json
                data = json.loads(script.string or "")
                if isinstance(data, dict):
                    name = data.get("name") or data.get("productName")
                    if name and len(name) > 8 and not _is_seller_name(name, soup):
                        print(f"[Daraz] Product name from JSON-LD: {name[:60]}")
                        return name.strip()[:100]
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict):
                            name = item.get("name") or item.get("productName")
                            if name and len(name) > 8 and not _is_seller_name(name, soup):
                                return name.strip()[:100]
            except:
                continue

        # ── Try meta tags ──
        meta_title = soup.find("meta", property="og:title")
        if meta_title:
            content = meta_title.get("content", "").strip()
            # Daraz og:title format: "Product Name | Daraz.pk"
            if "|" in content:
                content = content.split("|")[0].strip()
            if content and len(content) > 8 and not _is_seller_name(content, soup):
                print(f"[Daraz] Product name from og:title: {content[:60]}")
                return content[:100]

        # ── Title tag fallback ──
        title_tag = soup.find("title")
        if title_tag:
            title_text = title_tag.get_text(strip=True)
            # Remove "| Daraz.pk" suffix
            for suffix in [" | Daraz.pk", " | daraz.pk", " - Daraz", " | Daraz"]:
                if suffix in title_text:
                    title_text = title_text.replace(suffix, "").strip()
            if title_text and len(title_text) > 8:
                print(f"[Daraz] Product name from <title>: {title_text[:60]}")
                return title_text[:100]

    # ── AMAZON specific ──
    elif platform == "amazon":
        amazon_selectors = [
            ("span",  {"id": "productTitle"}),
            ("h1",    {"class": "a-size-large"}),
            ("span",  {"class": "product-title-word-break"}),
        ]
        for tag, attrs in amazon_selectors:
            el = soup.find(tag, attrs)
            if el:
                text = el.get_text(strip=True)
                if text and len(text) > 5:
                    return text[:100]

    # ── Generic selectors for all other platforms ──
    generic_selectors = [
        ("h1",   {"id": "productTitle"}),
        ("span", {"class": "pdp-name"}),
        ("h1",   {"class": "product-title"}),
        ("h1",   {"class": "product-name"}),
        ("div",  {"class": "product-title"}),
        ("h1",   {"class": "item-title"}),
        ("span", {"itemprop": "name"}),
        ("h1",   {"class": "B_NuCI"}),
        ("span", {"class": "x-item-title__mainTitle"}),
    ]
    for tag, attrs in generic_selectors:
        el = soup.find(tag, attrs)
        if el:
            text = el.get_text(strip=True)
            if text and len(text) > 5:
                return text[:100]

    # ── Last resort: first meaningful h1 ──
    for h1 in soup.find_all("h1"):
        text = h1.get_text(strip=True)
        if text and len(text) > 10 and not _is_seller_name(text, soup):
            return text[:100]

    return "Product"


def _is_seller_name(candidate, soup):
    """
    Returns True if the candidate string looks like a seller/shop name
    rather than a product name. Checks against known seller elements.
    """
    candidate_lower = candidate.lower().strip()

    # Known non-product patterns
    bad_patterns = [
        r'^\d+\s*(items|products|results)',   # "24 items"
        r'^(shop|store|seller|brand)\s',       # starts with shop/store
        r'^(home|page|category|search)',        # navigation words
        r'^(login|sign in|register)',
    ]
    for pat in bad_patterns:
        if re.search(pat, candidate_lower):
            return True

    # Check if this exact text appears in a seller/shop element
    seller_selectors = [
        {"class": "seller-name"}, {"class": "shop-name"},
        {"class": "pdp-product-brand"}, {"class": "seller-info"},
        {"class": "store-name"}, {"data-qa-locator": "seller-name"},
    ]
    for sel in seller_selectors:
        el = soup.find(attrs=sel)
        if el and el.get_text(strip=True).lower() == candidate_lower:
            return True

    return False


# ─────────────────────────────────────────
# Generic review extractor (HTML scraping)
# ─────────────────────────────────────────
def extract_reviews_from_page(soup, platform, product_name):
    reviews = []
    selectors = [
        {"data-hook": "review-body"}, {"class": "review-text"},
        {"class": "review-content"},  {"class": "review-body"},
        {"class": "reviewText"},      {"class": "review_body"},
        {"class": "comment-content"}, {"class": "user-review"},
        {"class": "customer-review"}, {"itemprop": "reviewBody"},
        {"class": "t-ZTKy"},          {"class": "content"},
        {"class": "feedback"},        {"class": "testimonial"}
    ]
    for selector in selectors:
        blocks = soup.find_all(attrs=selector)
        if blocks:
            for block in blocks:
                text = block.get_text(separator=" ", strip=True)
                if text and 15 < len(text) < 2000:
                    reviews.append({"text": text, "product": product_name,
                                    "rating": 3, "category": "General"})
            if len(reviews) >= 3:
                return reviews
    return reviews


# ─────────────────────────────────────────────────────────────────────
# DARAZ SCRAPER — Fixed product name extraction
# ─────────────────────────────────────────────────────────────────────
def scrape_daraz(url, max_pages=3):
    reviews      = []
    product_name = "Daraz Product"

    # ── Step 1: Extract item ID ──
    match = re.search(r'-i(\d+)[-.]|itemId=(\d+)', url)
    if not match:
        return [], "Could not extract product ID from Daraz URL. Please paste a single product page URL."

    item_id = match.group(1) or match.group(2)
    print(f"[Daraz] item_id: {item_id}")

    # ── Step 2: Fetch product name with improved extraction ──
    try:
        session = get_session()
        res = session.get(url, timeout=12)
        if res.status_code == 200:
            soup = BeautifulSoup(res.content, 'html.parser')
            extracted = extract_product_name(soup, "daraz")
            if extracted and extracted not in ("Product", "Daraz Product"):
                product_name = extracted
        print(f"[Daraz] Final product name: {product_name}")
    except Exception as e:
        print(f"[Daraz] Could not fetch product name (non-critical): {e}")

    # ── Step 3: Try API endpoints ──
    api_bases = [
        f"https://www.daraz.pk/pdp/review/getReviewList?itemId={item_id}&pageSize=20&filter=0&sort=0",
        f"https://my.daraz.pk/pdp/review/getReviewList?itemId={item_id}&pageSize=20&filter=0&sort=0",
    ]

    working_base = None

    for base in api_bases:
        test_url = f"{base}&pageNo=1"
        print(f"[Daraz] Trying API: {test_url}")
        try:
            session = get_session()
            res     = session.get(test_url, timeout=15)
            print(f"[Daraz] Status: {res.status_code}")

            if res.status_code == 200:
                data  = res.json()
                items = (
                    data.get('model', {}).get('items', [])
                    or data.get('data',  {}).get('items', [])
                    or data.get('result',{}).get('items', [])
                    or []
                )
                working_base = base
                print(f"[Daraz] Success! Reviews on page 1: {len(items)}")

                for item in items:
                    text   = (item.get('reviewContent') or item.get('content') or '').strip()
                    rating = item.get('rating', 3)
                    if text and len(text) > 5:
                        reviews.append({
                            "text":     text,
                            "product":  product_name,   # ✅ uses real product name
                            "rating":   rating,
                            "category": "General"
                        })
                break

        except Exception as e:
            print(f"[Daraz] Endpoint failed ({base}): {e}")
            continue

    if not working_base:
        print("[Daraz] All API endpoints failed. Trying HTML fallback.")
        return scrape_daraz_html_fallback(url, product_name)

    # ── Step 4: Remaining pages ──
    for page in range(2, max_pages + 1):
        api_url = f"{working_base}&pageNo={page}"
        try:
            time.sleep(random.uniform(1.0, 2.0))
            session = get_session()
            res     = session.get(api_url, timeout=15)

            if res.status_code != 200:
                print(f"[Daraz] Page {page}: HTTP {res.status_code}. Stopping.")
                break

            data  = res.json()
            items = (
                data.get('model', {}).get('items', [])
                or data.get('data',  {}).get('items', [])
                or data.get('result',{}).get('items', [])
                or []
            )

            if not items:
                print(f"[Daraz] Page {page}: no more items. Done.")
                break

            for item in items:
                text   = (item.get('reviewContent') or item.get('content') or '').strip()
                rating = item.get('rating', 3)
                if text and len(text) > 5:
                    reviews.append({
                        "text":     text,
                        "product":  product_name,   # ✅ real product name
                        "rating":   rating,
                        "category": "General"
                    })
            print(f"[Daraz] Page {page}: {len(items)} reviews fetched")

        except Exception as e:
            print(f"[Daraz] Page {page} error: {e}")
            break

    print(f"[Daraz] Total reviews collected: {len(reviews)}")

    if not reviews:
        return scrape_daraz_html_fallback(url, product_name)

    return reviews, None


def scrape_daraz_html_fallback(url, product_name="Daraz Product"):
    """Fallback: parse any server-side rendered reviews from HTML."""
    reviews = []
    try:
        session = get_session()
        res     = session.get(url, timeout=15)
        if res.status_code != 200:
            return [], f"Daraz returned HTTP {res.status_code}."

        soup = BeautifulSoup(res.content, 'html.parser')

        # ✅ Re-attempt product name extraction in fallback too
        if product_name == "Daraz Product":
            extracted = extract_product_name(soup, "daraz")
            if extracted and extracted != "Product":
                product_name = extracted

        for sel in [
            {"class": "mod-reviews"}, {"class": "item-content"},
            {"class": "review-item"}, {"class": "review-content"},
            {"class": "reviewContent"},
        ]:
            for block in soup.find_all(attrs=sel):
                text = block.get_text(separator=" ", strip=True)
                if text and 15 < len(text) < 2000:
                    reviews.append({
                        "text":     text,
                        "product":  product_name,
                        "rating":   3,
                        "category": "General"
                    })

        if not reviews:
            return [], (
                "No reviews found. This product may have no reviews yet, "
                "or Daraz is loading them via JavaScript. "
                "Open the product page in your browser to check."
            )
    except Exception as e:
        return [], f"HTML fallback error: {str(e)}"

    return reviews, None


# ─────────────────────────────────────────
# AMAZON SCRAPER
# ─────────────────────────────────────────
def scrape_amazon(url, max_pages=3):
    reviews      = []
    product_name = "Amazon Product"
    try:
        match = re.search(r'/dp/([A-Z0-9]{10})|/product/([A-Z0-9]{10})', url)
        if not match:
            return [], "Could not extract product ID from Amazon URL."
        asin = match.group(1) or match.group(2)

        try:
            session = get_session()
            res     = session.get(url, timeout=10)
            soup    = BeautifulSoup(res.content, 'html.parser')
            product_name = extract_product_name(soup, "amazon")
        except:
            pass

        for page in range(1, max_pages + 1):
            reviews_url = (
                f"https://www.amazon.com/product-reviews/{asin}"
                f"?pageNumber={page}&sortBy=recent"
            )
            try:
                session      = get_session()
                res          = session.get(reviews_url, timeout=10)
                if res.status_code == 200:
                    soup         = BeautifulSoup(res.content, 'html.parser')
                    page_reviews = extract_reviews_from_page(soup, "amazon", product_name)
                    if not page_reviews:
                        break
                    reviews.extend(page_reviews)
                    time.sleep(random.uniform(1, 2))
                else:
                    break
            except Exception as e:
                print(f"Amazon page {page} error: {e}")
                break
    except Exception as e:
        return [], str(e)
    return reviews, None


# ─────────────────────────────────────────
# GENERIC SCRAPER
# ─────────────────────────────────────────
def scrape_generic(url, max_pages=3):
    reviews      = []
    domain       = get_domain(url)
    platform     = detect_platform(url)
    product_name = f"{domain} Product"
    try:
        session = get_session()
        res     = session.get(url, timeout=15)
        if res.status_code != 200:
            return [], f"Could not access the website. Status: {res.status_code}"

        soup         = BeautifulSoup(res.content, 'html.parser')
        extracted    = extract_product_name(soup, platform)
        product_name = extracted if (extracted and extracted != "Product") else f"{domain} Product"

        page_reviews = extract_reviews_from_page(soup, platform, product_name)
        reviews.extend(page_reviews)

        if max_pages > 1:
            for page in range(2, max_pages + 1):
                for pattern in [url + f"?page={page}", url + f"&page={page}"]:
                    try:
                        session      = get_session()
                        res          = session.get(pattern, timeout=10)
                        if res.status_code == 200:
                            page_soup    = BeautifulSoup(res.content, 'html.parser')
                            page_reviews = extract_reviews_from_page(page_soup, platform, product_name)
                            if page_reviews:
                                reviews.extend(page_reviews)
                                break
                    except:
                        continue
                time.sleep(random.uniform(1, 2))

    except requests.exceptions.ConnectionError:
        return [], f"Could not connect to {domain}."
    except requests.exceptions.Timeout:
        return [], f"Connection to {domain} timed out."
    except Exception as e:
        return [], str(e)

    seen   = set()
    unique = []
    for rev in reviews:
        key = rev['text'][:100]
        if key not in seen:
            seen.add(key)
            unique.append(rev)

    if not unique:
        return [], "No reviews found. The site may load reviews via JavaScript."
    return unique, None


# ─────────────────────────────────────────
# CATEGORY PAGE
# ─────────────────────────────────────────
def extract_product_links_from_category(url, max_products=10):
    product_links = []
    try:
        session = get_session()
        res     = session.get(url, timeout=15)
        soup    = BeautifulSoup(res.content, 'html.parser')

        if "daraz" in url.lower():
            links = soup.find_all('a', href=re.compile(r'/products/'))
            for link in links[:max_products]:
                href = link.get('href', '')
                if href.startswith('//'): href = 'https:' + href
                elif href.startswith('/'): href = 'https://www.daraz.pk' + href
                if href and href not in product_links:
                    product_links.append(href)
        elif "amazon" in url.lower():
            links = soup.find_all('a', href=re.compile(r'/dp/[A-Z0-9]{10}'))
            for link in links[:max_products]:
                href = link.get('href', '')
                if href.startswith('/'): href = 'https://www.amazon.com' + href
                if href and href not in product_links:
                    product_links.append(href)
        else:
            links = soup.find_all('a', href=True)
            for link in links:
                href = link.get('href', '')
                if any(kw in href.lower() for kw in ['product', 'item', 'detail', 'p/']):
                    if href.startswith('/'):
                        base = urlparse(url)
                        href = f"{base.scheme}://{base.netloc}{href}"
                    if href.startswith('http') and href not in product_links:
                        product_links.append(href)
                if len(product_links) >= max_products:
                    break
    except Exception as e:
        print(f"Category page extraction error: {e}")
    return product_links


# ─────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────
def scrape_reviews(url, max_pages=3):
    platform = detect_platform(url)
    print(f"Platform detected: {platform}")

    if is_category_page(url):
        print("Category page detected — extracting product links first")
        product_links = extract_product_links_from_category(url, max_products=5)
        if not product_links:
            return [], "This looks like a category page. Please open a specific product page and copy that URL instead.", platform

        all_reviews = []
        for product_url in product_links[:3]:
            print(f"Scraping product: {product_url}")
            if platform == "daraz":
                revs, err = scrape_daraz(product_url, max_pages=1)
            elif platform == "amazon":
                revs, err = scrape_amazon(product_url, max_pages=1)
            else:
                revs, err = scrape_generic(product_url, max_pages=1)
            if revs:
                all_reviews.extend(revs)
            time.sleep(random.uniform(1, 2))

        if not all_reviews:
            return [], "Could not extract reviews from this category page. Please use a direct product page URL.", platform
        return all_reviews, None, platform

    if platform == "daraz":
        reviews, error = scrape_daraz(url, max_pages)
        return reviews, error, "daraz"
    elif platform == "amazon":
        reviews, error = scrape_amazon(url, max_pages)
        return reviews, error, "amazon"
    else:
        reviews, error = scrape_generic(url, max_pages)
        domain = get_domain(url)
        return reviews, error, domain
import json
from unittest.mock import Mock, call

import pytest
import requests

import ai_service


def make_response(status_code, payload=None, headers=None):
    response = requests.Response()
    response.status_code = status_code
    response.headers.update(headers or {})
    response._content = json.dumps(payload or {}).encode("utf-8")
    response.url = "https://provider.test/v1/chat/completions"
    return response


@pytest.fixture()
def configured_llm(monkeypatch):
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key-not-for-output")
    monkeypatch.setattr(ai_service, "LLM_BASE_URL", "https://provider.test/v1")
    monkeypatch.setattr(ai_service, "LLM_MODEL", "test-model")
    return monkeypatch


def test_429_retries_once_then_returns_reply(configured_llm):
    post = Mock(side_effect=[
        make_response(429),
        make_response(200, {
            "choices": [{"message": {"content": "Recovered response"}}],
        }),
    ])
    configured_llm.setattr(ai_service.requests, "post", post)
    sleep = Mock()
    configured_llm.setattr(ai_service.time, "sleep", sleep)

    answer = ai_service.ask_llm("system", "user")

    assert answer == "Recovered response"
    assert post.call_count == 2
    assert all(call_item.kwargs["timeout"] == 60 for call_item in post.call_args_list)
    sleep.assert_called_once_with(2)


def test_repeated_429_raises_rate_limit_message_after_two_retries(configured_llm):
    post = Mock(side_effect=[make_response(429) for _ in range(3)])
    configured_llm.setattr(ai_service.requests, "post", post)
    sleep = Mock()
    configured_llm.setattr(ai_service.time, "sleep", sleep)

    with pytest.raises(ai_service.AIUnavailable) as error:
        ai_service.ask_llm("system", "user")

    assert str(error.value) == (
        "The AI service is rate limited. Wait a minute and try again."
    )
    assert post.call_count == 3
    assert sleep.call_args_list == [call(2), call(5)]


def test_retry_after_is_capped_at_ten_seconds(configured_llm):
    post = Mock(side_effect=[
        make_response(503, headers={"Retry-After": "30"}),
        make_response(200, {
            "choices": [{"message": {"content": "Recovered response"}}],
        }),
    ])
    configured_llm.setattr(ai_service.requests, "post", post)
    sleep = Mock()
    configured_llm.setattr(ai_service.time, "sleep", sleep)

    assert ai_service.ask_llm("system", "user") == "Recovered response"
    sleep.assert_called_once_with(10)


def test_timeout_raises_clear_message_and_chains_cause(configured_llm):
    timeout = requests.Timeout("private transport detail")
    configured_llm.setattr(ai_service.requests, "post", Mock(side_effect=timeout))

    with pytest.raises(ai_service.AIUnavailable) as error:
        ai_service.ask_llm("system", "user")

    assert str(error.value) == "The AI service timed out. Try again."
    assert error.value.__cause__ is timeout


@pytest.mark.parametrize(
    ("status_code", "payload", "message"),
    [
        (
            401,
            {"error": {"message": "unauthorized"}},
            "The AI key was rejected. Check LLM_API_KEY in backend/.env.",
        ),
        (
            403,
            {"error": {"message": "forbidden"}},
            "The AI key was rejected. Check LLM_API_KEY in backend/.env.",
        ),
        (
            404,
            {"error": {"message": "model not found"}},
            "The AI model name was not found. Check LLM_MODEL in backend/.env.",
        ),
        (
            400,
            {"error": {"code": "model_not_found"}},
            "The AI model name was not found. Check LLM_MODEL in backend/.env.",
        ),
    ],
)
def test_client_errors_are_not_retried_and_are_mapped(
    configured_llm, status_code, payload, message
):
    post = Mock(return_value=make_response(status_code, payload))
    configured_llm.setattr(ai_service.requests, "post", post)
    sleep = Mock()
    configured_llm.setattr(ai_service.time, "sleep", sleep)

    with pytest.raises(ai_service.AIUnavailable) as error:
        ai_service.ask_llm("system", "user")

    assert str(error.value) == message
    post.assert_called_once()
    sleep.assert_not_called()


def test_other_5xx_retries_twice_then_returns_generic_message(configured_llm):
    post = Mock(side_effect=[make_response(502) for _ in range(3)])
    configured_llm.setattr(ai_service.requests, "post", post)
    sleep = Mock()
    configured_llm.setattr(ai_service.time, "sleep", sleep)

    with pytest.raises(ai_service.AIUnavailable) as error:
        ai_service.ask_llm("system", "user")

    assert str(error.value) == "The AI service request failed."
    assert post.call_count == 3
    assert sleep.call_args_list == [call(2), call(5)]

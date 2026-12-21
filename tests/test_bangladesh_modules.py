"""Mock tests for the Bangladesh shopping modules.

Run with: python -m pytest tests/test_bangladesh_modules.py
No network access is used; a fake client replays recorded response shapes.
"""
import asyncio
import json

from holehe.modules.shopping.batabd import batabd
from holehe.modules.shopping.sindabad import sindabad


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self.text = payload if isinstance(payload, str) else json.dumps(payload)


class FakeClient:
    def __init__(self, response):
        # response may be a single FakeResponse or a list replayed in order
        self.responses = response if isinstance(response, list) else [response]
        self.calls = []

    def _next(self):
        if len(self.responses) > 1:
            return self.responses.pop(0)
        return self.responses[0]

    async def post(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self._next()

    async def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self._next()


def run(module, response, email="someone@example.com"):
    out = []
    client = FakeClient(response)
    asyncio.run(module(email, client, out))
    assert len(out) == 1
    return out[0], client


def test_batabd_not_registered():
    result, client = run(
        batabd,
        FakeResponse(200, {"ReturnCode": 253,
                           "ReturnMessage": "Member ID does not exists."}),
    )
    assert result["exists"] is False
    assert result["rateLimit"] is False
    # Only the silent pre-check endpoint may be called, never forgotPassword.
    assert "GetEasyCustomerDetails" in client.calls[0][0]
    assert "forgotPassword" not in client.calls[0][0]


def test_batabd_registered():
    result, _ = run(
        batabd,
        FakeResponse(200, {"ReturnCode": 0, "EcommerceCustomer": True}),
    )
    assert result["exists"] is True
    assert result["rateLimit"] is False


def test_batabd_unknown_response_is_rate_limit():
    result, _ = run(batabd, FakeResponse(200, {"ReturnCode": 999}))
    assert result["exists"] is False
    assert result["rateLimit"] is True


def test_batabd_http_error_is_rate_limit():
    result, _ = run(batabd, FakeResponse(403, "blocked"))
    assert result["exists"] is False
    assert result["rateLimit"] is True


def test_sindabad_not_registered():
    result, client = run(sindabad, FakeResponse(200, True))
    assert result["exists"] is False
    assert result["rateLimit"] is False
    assert "isEmailAvailable" in client.calls[0][0]
    assert "email-otp" not in client.calls[0][0]


def test_sindabad_registered():
    result, _ = run(sindabad, FakeResponse(200, False))
    assert result["exists"] is True
    assert result["rateLimit"] is False


def test_sindabad_gmail_dotless_variant_registered():
    result, client = run(
        sindabad,
        [FakeResponse(200, True), FakeResponse(200, False)],
        email="some.one@gmail.com",
    )
    assert result["exists"] is True
    assert len(client.calls) == 2
    assert client.calls[1][1]["json"]["customer_email"] == "someone@gmail.com"


def test_sindabad_http_error_is_rate_limit():
    result, _ = run(sindabad, FakeResponse(403, "blocked"))
    assert result["exists"] is False
    assert result["rateLimit"] is True

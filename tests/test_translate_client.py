import requests

from screen_translator.core.translate import LibreTranslateClient


class FakeResponse:
    def __init__(self, payload: dict, status: int = 200) -> None:
        self._payload = payload
        self.status_code = status

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"status {self.status_code}")

    def json(self) -> dict:
        return self._payload


class FakeSession:
    def __init__(self, payloads: list[dict]) -> None:
        self._payloads = payloads
        self.calls = 0

    def post(self, *args, **kwargs):
        self.calls += 1
        data = self._payloads[min(self.calls - 1, len(self._payloads) - 1)]
        return FakeResponse(data)


def test_translate_success() -> None:
    session = FakeSession([{"translatedText": "안녕", "detectedLanguage": "en"}])
    client = LibreTranslateClient(endpoint="http://fake", session=session, retries=0)
    result = client.translate("hello", target_language="ko")
    assert result.translated_text == "안녕"
    assert result.error is None


def test_translate_failure() -> None:
    class ErrorSession:
        def post(self, *args, **kwargs):
            raise requests.RequestException("network down")

    client = LibreTranslateClient(endpoint="http://fake", session=ErrorSession(), retries=0)
    result = client.translate("hello", target_language="ko")
    assert result.error is not None
    assert result.translated_text is None


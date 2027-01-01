import json

import pytest

from fir_intelligence.gemini_client import (
    GeminiLLMClient
)


def mock_generate(prompt):

    return json.dumps({
        "accident_location": {
            "value": "Example Road",
            "page_number": 1,
            "source_text": (
                "A road accident occurred "
                "on Example Road."
            )
        }
    })


def test_gemini_json_response():

    client = GeminiLLMClient(mock_generate)

    result = client.generate(
        "Extract accident information."
    )

    assert isinstance(result, dict)

    assert result["accident_location"]["value"] == (
        "Example Road"
    )


def test_empty_prompt():

    client = GeminiLLMClient(mock_generate)

    with pytest.raises(ValueError):
        client.generate("")


def test_oversized_prompt():

    client = GeminiLLMClient(mock_generate)

    with pytest.raises(ValueError):
        client.generate("a" * 100_001)


def test_invalid_json():

    client = GeminiLLMClient(
        lambda prompt: "Invalid response"
    )

    with pytest.raises(ValueError):
        client.generate("Extract FIR information.")


def test_api_failure():

    def failed_generate(prompt):
        raise RuntimeError("API unavailable")

    client = GeminiLLMClient(failed_generate)

    with pytest.raises(RuntimeError):
        client.generate("Extract FIR information.")


def test_json_code_block():

    client = GeminiLLMClient(
        lambda prompt: '```json\n{"test": true}\n```'
    )

    result = client.generate("Test prompt")

    assert result["test"] is True
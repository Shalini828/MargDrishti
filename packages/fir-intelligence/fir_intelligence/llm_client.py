import json
from typing import Protocol, Callable


class LLMClient(Protocol):

    def generate(self, prompt: str) -> dict:
        ...


class CallableLLMClient:

    def __init__(
        self,
        generate_function: Callable[[str], str]
    ):
        self.generate_function = generate_function

    def generate(self, prompt: str) -> dict:

        response = self.generate_function(prompt)

        if not isinstance(response, str):
            raise ValueError("Expected a text response.")

        if len(response) > 100_000:
            raise ValueError("LLM response is too large.")

        response = response.strip()

        if response.startswith("```"):
            lines = response.splitlines()

            if lines[-1].strip() == "```":
                response = "\n".join(lines[1:-1])

        result = json.loads(response)

        if not isinstance(result, dict):
            raise ValueError(
                "LLM response must be a JSON object."
            )

        return result
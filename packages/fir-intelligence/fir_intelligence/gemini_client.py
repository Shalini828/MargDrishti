from typing import Callable

from .llm_client import CallableLLMClient


class GeminiLLMClient:

    def __init__(
        self,
        generate_function: Callable[[str], str]
    ):

        self.client = CallableLLMClient(
            generate_function
        )

    def generate(self, prompt: str) -> dict:

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if len(prompt) > 100_000:
            raise ValueError(
                "Document exceeds AI input limit."
            )

        return self.client.generate(prompt)
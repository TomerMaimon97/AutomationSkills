"""Gemini integration: Google's AI models, which write answers."""

from typing import Final

import httpx2
from google import genai
from google.genai import errors, types

from utilities.types.answer_writer import AnswerError

# The second is asked when the first is overloaded, too slow or over its limit.
MODELS: Final = ("gemini-3.8-flash", "gemini-3.6-flash")


class GeminiClient:
    """Asks Gemini for one answer. It gets no tools, so it can read and change nothing itself.

    Example:
        text = GeminiClient(key).write(instructions, data, "Why did this fail?")
    """

    seconds_per_model = 20
    # This includes what the model writes for itself while it thinks.
    most_tokens = 4_000

    def __init__(self, key: str, address: str | None = None) -> None:
        self._client = genai.Client(
            api_key=key,
            http_options=types.HttpOptions(
                base_url=address,
                timeout=self.seconds_per_model * 1000,
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )

    def write(self, instructions: str, data: str, question: str) -> str:
        """Return the answer.

        Raises:
            AnswerError: If no model answers completely and in time.
        """
        problems = []
        for model in MODELS:
            try:
                answer = self._ask(model, instructions, f"DATA:\n{data}\n\nQUESTION:\n{question}")
            # A reply that is not JSON raises a ValueError.
            except (errors.APIError, httpx2.HTTPError, ValueError) as error:
                # Only the kind of error, because Google's text can repeat what was sent.
                code = getattr(error, "code", "")
                problems.append(f"{model}: {type(error).__name__} {code}".strip())
                continue
            finished = [choice.finish_reason for choice in answer.candidates or ()]
            if answer.text and finished == [types.FinishReason.STOP]:
                return answer.text.strip()
            problems.append(f"{model}: finished with {[str(reason) for reason in finished]}")
        raise AnswerError("; ".join(problems))

    def _ask(self, model: str, instructions: str, text: str) -> types.GenerateContentResponse:
        return self._client.models.generate_content(
            model=model,
            contents=text,
            config=types.GenerateContentConfig(
                system_instruction=instructions,
                max_output_tokens=self.most_tokens,
                thinking_config=types.ThinkingConfig(thinking_level=types.ThinkingLevel.LOW),
            ),
        )

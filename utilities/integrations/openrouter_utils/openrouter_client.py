"""OpenRouter integration: AI models that write answers."""

import time
from typing import Final

import httpx2
from pydantic import TypeAdapter

from utilities.types.answer_writer import AnswerError
from utilities.types.json import Json
from utilities.types.model_answer import ModelReply

ADDRESS: Final = "https://openrouter.ai/api/v1"
# Only free models. The second is asked when the first is overloaded, too slow or over its limit.
MODELS: Final = ("nvidia/nemotron-3.5-super-vl:free", "nvidia/nemotron-3.5-lightning:free")
FINISHED: Final = "stop"
REPLY: Final = TypeAdapter(ModelReply)


class OpenRouterClient:
    """Asks a model for one answer. It gets no tools, so it can read and change nothing itself.

    Example:
        text = OpenRouterClient(key).write(instructions, data, "Why did this fail?")
    """

    seconds_per_model = 25
    most_tokens = 1_500

    def __init__(self, key: str, address: str = ADDRESS) -> None:
        self._client = httpx2.Client(
            base_url=address, headers={"Authorization": f"Bearer {key}"}, timeout=10
        )

    def write(self, instructions: str, data: str, question: str) -> str:
        """Return the answer.

        Raises:
            AnswerError: If no model answers completely and in time.
        """
        problems = []
        for model in MODELS:
            try:
                reply = self._ask(model, instructions, f"DATA:\n{data}\n\nQUESTION:\n{question}")
            # A reply in another form raises a ValueError.
            except (httpx2.HTTPError, TimeoutError, ValueError) as error:
                # Only the kind of error, because its text can repeat what was sent.
                answer = getattr(error, "response", None)
                code = getattr(answer, "status_code", "")
                problems.append(f"{model}: {type(error).__name__} {code}".strip())
                continue
            for choice in reply.choices:
                if choice.message.content and choice.finish_reason == FINISHED:
                    return choice.message.content.strip()
            problems.append(f"{model}: {[choice.finish_reason for choice in reply.choices]}")
        raise AnswerError("; ".join(problems))

    def _ask(self, model: str, instructions: str, text: str) -> ModelReply:
        content: Json = {
            "model": model,
            "messages": [
                {"role": "system", "content": instructions},
                {"role": "user", "content": text},
            ],
            "max_tokens": self.most_tokens,
            # Thinking first takes these models over 45 seconds.
            "reasoning": {"enabled": False},
        }
        # OpenRouter sends blanks while a model works, so only a total limit ends a slow one.
        deadline = time.monotonic() + self.seconds_per_model
        body = b""
        with self._client.stream("POST", "/chat/completions", json=content) as answer:
            answer.raise_for_status()
            for part in answer.iter_bytes():
                if time.monotonic() > deadline:
                    raise TimeoutError
                body += part
        return REPLY.validate_json(body)

"""The part we use of an AI model's reply in the format of OpenAI, which OpenRouter shares."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelMessage:
    """What the model wrote."""

    content: str | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelChoice:
    """One answer, and why the model stopped writing it."""

    message: ModelMessage
    finish_reason: str | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelReply:
    """The whole reply. An error can arrive with status 200, and then has no choices."""

    choices: tuple[ModelChoice, ...]

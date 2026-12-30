"""Test data for the AI assistant. No test asks a real AI."""

from resources.messages import ServerMessage
from utilities.types.json import Json

REAL_CASE = "TC-0001"
INVENTED_CASE = "TC-9999"
ANSWER_TEXT = f"<b>{REAL_CASE}</b> failed, and so did {INVENTED_CASE}."
ANSWER: Json = {"text": ANSWER_TEXT, "records": [REAL_CASE]}
WITH_AI: Json = {"has_assistant": True}
WITHOUT_AI: Json = {"has_assistant": False}
LIMIT_REACHED: Json = {"detail": ServerMessage.ASKED_ENOUGH.value}
QUESTION_TEXT = "Which test fails most?"
SUMMARISE = "Summarise this run"
ATTENTION = "What needs attention first?"
ATTENTION_ON_SITE = f"{ATTENTION} Only about SauceDemo."
FLAKY = "What is a flaky test?"
FLAKY_ANSWER = "sometimes passes and sometimes fails"
WHY = "Why did this fail?"
# The place of the failed test in a made-up run, which shows its failures first.
FAILED_RESULT = 1

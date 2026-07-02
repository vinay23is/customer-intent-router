"""IntentClassifier agent: classifies a customer message using Gemini structured output."""

import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from intent_router.schemas import IntentClassification

load_dotenv()

CLASSIFICATION_PROMPT = """You are an intent classification engine for a customer support system.
Classify the customer message below into exactly one of these intents:

- billing: payments, invoices, charges, refunds, subscription cost questions
- technical: bugs, errors, product not working, setup/how-to problems
- upgrade: wanting more features, a higher tier plan, or add-ons
- complaint: dissatisfaction, negative experience, poor service quality
- general: greetings, small talk, or anything that doesn't fit the above

Customer message: "{message}"

Return the intent, a confidence score between 0 and 1, and a one-sentence reason."""


class IntentClassifier:
    def __init__(self, model: str = "gemini-flash-latest", temperature: float = 0.0):
        llm = ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            google_api_key=os.environ.get("GOOGLE_API_KEY"),
        )
        self._structured_llm = llm.with_structured_output(IntentClassification)

    def classify(self, message: str) -> IntentClassification:
        prompt = CLASSIFICATION_PROMPT.format(message=message)
        return self._structured_llm.invoke(prompt)

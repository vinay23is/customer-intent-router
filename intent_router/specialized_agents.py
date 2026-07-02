"""Specialized action agents invoked by the ActionRouter.

Each agent wraps a Gemini structured-output call and normalizes its result
into the shared AgentResponse shape (action_type, response, confidence_score,
next_best_action).
"""

import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from intent_router.schemas import (
    AgentResponse,
    EscalationDecision,
    FAQAnswer,
    FollowUpQuestion,
    OfferRecommendation,
)

load_dotenv()

FAQ_KNOWLEDGE_BASE = """
- Refunds are issued within 5-7 business days to the original payment method.
- Invoices can be downloaded from Account > Billing > Invoice History.
- Subscription plans renew automatically unless canceled 24 hours before the renewal date.
- Password resets are sent to the account's registered email and expire after 1 hour.
- The mobile app supports iOS 15+ and Android 10+.
- API rate limits are 100 requests/minute on the Pro plan, 20 requests/minute on the Free plan.
"""

OFFER_CATALOG = """
- Pro Plan Upgrade: unlocks higher API rate limits, priority support, and advanced analytics.
- Annual Billing Discount: switching from monthly to annual billing saves 20%.
- Add-on Storage Pack: +50GB storage for accounts hitting storage limits.
- Enterprise Plan: dedicated account manager, SSO, and custom SLAs for large teams.
"""


def _llm(model: str = "gemini-flash-latest", temperature: float = 0.2) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=model,
        temperature=temperature,
        google_api_key=os.environ.get("GOOGLE_API_KEY"),
    )


class FAQAgent:
    """Handles billing/technical questions answerable from the FAQ knowledge base."""

    def __init__(self):
        self._structured_llm = _llm().with_structured_output(FAQAnswer)

    def handle(self, message: str) -> AgentResponse:
        prompt = f"""You are a customer support FAQ agent. Answer the customer's question using
only the knowledge base below. If the knowledge base doesn't cover it, say so and give your
best general guidance, with lower confidence.

Knowledge base:
{FAQ_KNOWLEDGE_BASE}

Customer message: "{message}"
"""
        result: FAQAnswer = self._structured_llm.invoke(prompt)
        next_action = "send_faq_answer" if result.confidence >= 0.6 else "route_to_human_agent"
        return AgentResponse(
            action_type="faq_answer",
            response=result.answer,
            confidence_score=result.confidence,
            next_best_action=next_action,
        )


class EscalationAgent:
    """Handles complaints; decides whether a human agent needs to step in."""

    def __init__(self):
        self._structured_llm = _llm().with_structured_output(EscalationDecision)

    def handle(self, message: str) -> AgentResponse:
        prompt = f"""You are a customer support triage agent reviewing a complaint. Decide whether
it should be escalated to a human agent, explain why, and rate its severity (low, medium, high).

Customer message: "{message}"
"""
        result: EscalationDecision = self._structured_llm.invoke(prompt)
        severity_confidence = {"low": 0.5, "medium": 0.75, "high": 0.95}.get(
            result.severity.lower(), 0.6
        )
        next_action = "escalate_to_human_agent" if result.should_escalate else "send_apology_response"
        return AgentResponse(
            action_type="escalation_review",
            response=result.reason,
            confidence_score=severity_confidence,
            next_best_action=next_action,
        )


class OfferAgent:
    """Handles upgrade interest; recommends a relevant offer from the catalog."""

    def __init__(self):
        self._structured_llm = _llm().with_structured_output(OfferRecommendation)

    def handle(self, message: str) -> AgentResponse:
        prompt = f"""You are a customer support upsell agent. Recommend the single best-fitting
offer from the catalog below for this customer, and explain why in one or two sentences.

Offer catalog:
{OFFER_CATALOG}

Customer message: "{message}"
"""
        result: OfferRecommendation = self._structured_llm.invoke(prompt)
        return AgentResponse(
            action_type="offer_recommendation",
            response=f"{result.offer_name}: {result.offer_description}",
            confidence_score=result.confidence,
            next_best_action="present_offer_to_customer",
        )


class FollowUpAgent:
    """Handles general/ambiguous messages; asks a clarifying follow-up question."""

    def __init__(self):
        self._structured_llm = _llm().with_structured_output(FollowUpQuestion)

    def handle(self, message: str) -> AgentResponse:
        prompt = f"""You are a customer support agent handling a general or ambiguous message.
Ask one concise clarifying question that will help route this customer correctly.

Customer message: "{message}"
"""
        result: FollowUpQuestion = self._structured_llm.invoke(prompt)
        return AgentResponse(
            action_type="follow_up_question",
            response=result.question,
            confidence_score=result.confidence,
            next_best_action="await_customer_reply",
        )

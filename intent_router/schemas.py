"""Pydantic schemas shared across the intent classifier and the specialized agents."""

from enum import Enum

from pydantic import BaseModel, Field


class Intent(str, Enum):
    BILLING = "billing"
    TECHNICAL = "technical"
    UPGRADE = "upgrade"
    COMPLAINT = "complaint"
    GENERAL = "general"


class IntentClassification(BaseModel):
    intent: Intent = Field(description="The single best-matching customer intent category")
    confidence: float = Field(ge=0, le=1, description="Confidence in the classification, 0-1")
    reasoning: str = Field(description="One-sentence justification for the classification")


class FAQAnswer(BaseModel):
    answer: str = Field(description="Direct answer to the customer's question")
    confidence: float = Field(ge=0, le=1, description="Confidence that the answer resolves the query")


class EscalationDecision(BaseModel):
    should_escalate: bool = Field(description="Whether this needs a human agent")
    reason: str = Field(description="Why this should or should not be escalated")
    severity: str = Field(description="One of: low, medium, high")


class OfferRecommendation(BaseModel):
    offer_name: str = Field(description="Name of the recommended offer/plan/add-on")
    offer_description: str = Field(description="Short pitch for why this offer fits the customer")
    confidence: float = Field(ge=0, le=1, description="Confidence that this offer fits the customer's need")


class FollowUpQuestion(BaseModel):
    question: str = Field(description="A clarifying follow-up question to ask the customer")
    confidence: float = Field(ge=0, le=1, description="Confidence that this question will unblock resolution")


class AgentResponse(BaseModel):
    """Normalized shape returned by every specialized agent."""

    action_type: str
    response: str
    confidence_score: float
    next_best_action: str


class RouteResult(BaseModel):
    """Full record of a single routing decision, as written to the log file."""

    timestamp: str
    message: str
    intent: Intent
    intent_confidence: float
    intent_reasoning: str
    agent: str
    action_type: str
    response: str
    confidence_score: float
    next_best_action: str

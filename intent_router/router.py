"""ActionRouter: classifies intent, dispatches to the matching specialized agent,
and logs the routing decision."""

from datetime import datetime, timezone
from typing import Optional

from intent_router.classifier import IntentClassifier
from intent_router.logging_utils import RoutingLogger
from intent_router.schemas import Intent, RouteResult
from intent_router.specialized_agents import (
    EscalationAgent,
    FAQAgent,
    FollowUpAgent,
    OfferAgent,
)

# billing/technical questions are answerable from the FAQ knowledge base;
# upgrade interest goes to the offer agent; complaints get triaged for escalation;
# anything else falls back to a clarifying follow-up.
INTENT_TO_AGENT = {
    Intent.BILLING: "faq_agent",
    Intent.TECHNICAL: "faq_agent",
    Intent.UPGRADE: "offer_agent",
    Intent.COMPLAINT: "escalation_agent",
    Intent.GENERAL: "follow_up_agent",
}


class ActionRouter:
    def __init__(self, logger: Optional[RoutingLogger] = None):
        self.classifier = IntentClassifier()
        self.agents = {
            "faq_agent": FAQAgent(),
            "escalation_agent": EscalationAgent(),
            "offer_agent": OfferAgent(),
            "follow_up_agent": FollowUpAgent(),
        }
        self.logger = logger or RoutingLogger()

    def route(self, message: str) -> RouteResult:
        classification = self.classifier.classify(message)
        agent_name = INTENT_TO_AGENT[classification.intent]
        agent_response = self.agents[agent_name].handle(message)

        result = RouteResult(
            timestamp=datetime.now(timezone.utc).isoformat(),
            message=message,
            intent=classification.intent,
            intent_confidence=classification.confidence,
            intent_reasoning=classification.reasoning,
            agent=agent_name,
            action_type=agent_response.action_type,
            response=agent_response.response,
            confidence_score=agent_response.confidence_score,
            next_best_action=agent_response.next_best_action,
        )
        self.logger.log(result)
        return result

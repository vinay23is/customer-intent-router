"""Pytest suite for the intent router.

Structural tests (schema validation, endpoint wiring) run with a stubbed
ActionRouter and need no API key. The live accuracy test calls Gemini for
real and is skipped automatically when GOOGLE_API_KEY isn't set.
"""

import os

import pytest
from fastapi.testclient import TestClient

from intent_router.schemas import AgentResponse, Intent, IntentClassification
from intent_router.test_cases import TEST_CASES

requires_api_key = pytest.mark.skipif(
    not os.environ.get("GOOGLE_API_KEY"), reason="GOOGLE_API_KEY not set"
)


class _StubClassifier:
    def classify(self, message: str) -> IntentClassification:
        return IntentClassification(intent=Intent.GENERAL, confidence=0.9, reasoning="stub")


class _StubAgent:
    def handle(self, message: str) -> AgentResponse:
        return AgentResponse(
            action_type="stub_action",
            response="stub response",
            confidence_score=0.9,
            next_best_action="stub_next_action",
        )


@pytest.fixture
def client(monkeypatch, tmp_path):
    from intent_router import main
    from intent_router.logging_utils import RoutingLogger

    main._router.classifier = _StubClassifier()
    for name in main._router.agents:
        main._router.agents[name] = _StubAgent()
    main._router.logger = RoutingLogger(tmp_path / "routing_log.json")

    return TestClient(main.app)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_classify_endpoint_shape(client):
    resp = client.post("/classify", json={"message": "hello there"})
    assert resp.status_code == 200
    body = resp.json()
    for field in (
        "intent",
        "intent_confidence",
        "agent",
        "action_type",
        "response",
        "confidence_score",
        "next_best_action",
    ):
        assert field in body


def test_classify_writes_log(client, tmp_path):
    client.post("/classify", json={"message": "hello there"})
    import json

    log_path = tmp_path / "routing_log.json"
    records = json.loads(log_path.read_text())
    assert len(records) == 1
    assert records[0]["message"] == "hello there"


@requires_api_key
@pytest.mark.parametrize("case", TEST_CASES, ids=[c["message"][:30] for c in TEST_CASES])
def test_live_intent_classification(case):
    from intent_router.classifier import IntentClassifier

    classifier = IntentClassifier()
    result = classifier.classify(case["message"])
    assert result.intent == case["expected_intent"], (
        f"expected {case['expected_intent']}, got {result.intent} for: {case['message']}"
    )

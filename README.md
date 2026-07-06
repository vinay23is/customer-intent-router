# Customer Intent Router

A FastAPI service that classifies incoming customer support messages by intent and routes each one to a specialized LLM agent that decides the next best action.

## What problem does this solve?
Support teams get a flood of messages that all need different handling: billing questions need FAQ answers, complaints need triage, upgrade interest needs an offer, and vague messages need a clarifying question. Instead of one generic chatbot trying to do everything, this project splits the problem into a classification step plus a set of narrow, single-purpose agents, so each agent only has to be good at one job. It's a small, self-contained example of the "router + specialist agents" pattern used in production LLM systems.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **LLM:** Google Gemini (`gemini-flash-latest`) via `langchain-google-genai`, with structured/schema-constrained output through Pydantic
- **Validation:** Pydantic v2 models for every LLM response (classification, FAQ answers, escalation decisions, offers, follow-ups)
- **Testing/Eval:** pytest, plus a standalone offline evaluation script against a fixed 20-example test set

## Architecture
```
POST /classify  ->  ActionRouter.route(message)
                       |
                       v
                 IntentClassifier (Gemini, structured output)
                       |  intent: billing | technical | upgrade | complaint | general
                       v
        INTENT_TO_AGENT lookup dispatches to one of:
          - FAQAgent          (billing/technical -> answers from a static FAQ KB)
          - EscalationAgent   (complaint -> escalate decision + severity)
          - OfferAgent        (upgrade -> pitches one offer from a catalog)
          - FollowUpAgent     (general/ambiguous -> asks a clarifying question)
                       |
                       v
        RouteResult (intent, confidence, agent, action_type, response,
                      confidence_score, next_best_action)
                       |
                       v
        RoutingLogger appends the full decision to routing_log.json
```
Every agent returns a normalized `AgentResponse` (action_type, response, confidence_score, next_best_action) so the API always has a consistent shape regardless of which specialist handled the message.

## Key Features
- Single `/classify` endpoint that takes a raw customer message and returns a full routing decision, not just a label.
- Confidence-aware routing: e.g. the FAQ agent only auto-sends its answer if confidence >= 0.6, otherwise it routes to a human agent. The escalation agent maps severity (low/medium/high) to a confidence score rather than treating escalation as binary.
- Every routing decision (classification, chosen agent, response, next-best-action) is appended to an on-disk JSON log for later analysis.
- Offline evaluation harness (`intent_router/evaluate.py`) runs the classifier against 20 hand-labeled test messages covering all five intents and reports accuracy, writing per-example results to CSV.

## Interesting Engineering Decisions
- **Structured output over prompt parsing:** every LLM call goes through `with_structured_output(PydanticModel)` rather than asking the model for free text and regex-parsing it. This removes an entire class of "the model didn't format its answer correctly" bugs.
- **Router/specialist split instead of one mega-prompt:** classification and action-taking are two separate LLM calls with two separate schemas. This keeps each prompt small and focused, makes it easy to swap out or test one agent without touching the others, and means a bad classification only affects which specialist gets called, not how that specialist reasons.
- **Severity-to-confidence mapping in the escalation agent:** rather than asking the LLM to output a raw confidence score for escalation (which models are unreliable at), the code asks for a categorical severity (low/medium/high) and maps it to a fixed confidence value in code — a categorical judgment is more reliable than a hallucinated float.

## Running Locally
```bash
git clone https://github.com/vinay23is/customer-intent-router.git
cd customer-intent-router
pip install -r requirements.txt
cp .env.example .env   # add your GOOGLE_API_KEY
uvicorn intent_router.main:app --reload
```
Then POST to `http://localhost:8000/classify` with `{"message": "..."}`.

Run the offline evaluation:
```bash
python -m intent_router.evaluate
```

Run tests:
```bash
pytest
```

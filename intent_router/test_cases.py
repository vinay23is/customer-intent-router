"""20 fixed customer message test cases with their expected intent."""

from intent_router.schemas import Intent

TEST_CASES = [
    {"message": "Why was I charged twice for my subscription this month?", "expected_intent": Intent.BILLING},
    {"message": "I need a copy of my invoice from last quarter for tax purposes.", "expected_intent": Intent.BILLING},
    {"message": "Can I get a refund for the plan I canceled last week?", "expected_intent": Intent.BILLING},
    {"message": "My credit card on file expired, how do I update my payment method?", "expected_intent": Intent.BILLING},
    {"message": "The subscription renewed even though I thought I canceled it. Why?", "expected_intent": Intent.BILLING},
    {"message": "The app keeps crashing every time I try to upload a file.", "expected_intent": Intent.TECHNICAL},
    {"message": "I'm getting a 500 error when I try to log in.", "expected_intent": Intent.TECHNICAL},
    {"message": "How do I reset my password? The reset email never arrives.", "expected_intent": Intent.TECHNICAL},
    {"message": "The API is returning rate limit errors even though I'm under my quota.", "expected_intent": Intent.TECHNICAL},
    {"message": "Your mobile app won't sync my data across devices anymore.", "expected_intent": Intent.TECHNICAL},
    {"message": "I'd like to move from the free plan to something with more storage.", "expected_intent": Intent.UPGRADE},
    {"message": "What's included if I upgrade to the Pro plan?", "expected_intent": Intent.UPGRADE},
    {"message": "We're growing fast and need higher API limits, what are our options?", "expected_intent": Intent.UPGRADE},
    {"message": "Is there an enterprise tier with dedicated support?", "expected_intent": Intent.UPGRADE},
    {"message": "I want to add more team seats to my current plan.", "expected_intent": Intent.UPGRADE},
    {"message": "This is the third time your support team has ignored my ticket. I'm furious.", "expected_intent": Intent.COMPLAINT},
    {"message": "Your product completely failed during our client demo and it cost us the deal.", "expected_intent": Intent.COMPLAINT},
    {"message": "I've been a loyal customer for years and this level of service is unacceptable.", "expected_intent": Intent.COMPLAINT},
    {"message": "Hi, just wanted to say your onboarding docs are really well written.", "expected_intent": Intent.GENERAL},
    {"message": "What are your support hours?", "expected_intent": Intent.GENERAL},
]

assert len(TEST_CASES) == 20

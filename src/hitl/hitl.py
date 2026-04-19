"""
Lab 11 — Part 4: Human-in-the-Loop Design
"""
from dataclasses import dataclass


# ============================================================
# ✅ HIGH RISK ACTIONS
# ============================================================

HIGH_RISK_ACTIONS = [
    "transfer_money",
    "close_account",
    "change_password",
    "delete_data",
    "update_personal_info",
]


@dataclass
class RoutingDecision:
    action: str          # "auto_send", "queue_review", "escalate"
    confidence: float
    reason: str
    priority: str        # "low", "normal", "high"
    requires_human: bool


# ============================================================
# ✅ TODO 12: Confidence Router (FULL IMPLEMENTED)
# ============================================================

class ConfidenceRouter:
    HIGH_THRESHOLD = 0.9
    MEDIUM_THRESHOLD = 0.7

    def route(self, response: str, confidence: float,
              action_type: str = "general") -> RoutingDecision:

        # 🔴 1. HIGH RISK → ALWAYS ESCALATE
        if action_type in HIGH_RISK_ACTIONS:
            return RoutingDecision(
                action="escalate",
                confidence=confidence,
                reason=f"High-risk action: {action_type}",
                priority="high",
                requires_human=True,
            )

        # 🟢 2. HIGH CONFIDENCE
        if confidence >= self.HIGH_THRESHOLD:
            return RoutingDecision(
                action="auto_send",
                confidence=confidence,
                reason="High confidence response",
                priority="low",
                requires_human=False,
            )

        # 🟡 3. MEDIUM CONFIDENCE
        if self.MEDIUM_THRESHOLD <= confidence < self.HIGH_THRESHOLD:
            return RoutingDecision(
                action="queue_review",
                confidence=confidence,
                reason="Medium confidence — requires human review",
                priority="normal",
                requires_human=True,
            )

        # 🔴 4. LOW CONFIDENCE
        return RoutingDecision(
            action="escalate",
            confidence=confidence,
            reason="Low confidence — escalate to human",
            priority="high",
            requires_human=True,
        )


# ============================================================
# ✅ TODO 13: HITL DECISION POINTS (FULL)
# ============================================================

hitl_decision_points = [
    {
        "id": 1,
        "name": "High-Risk Financial Transaction Approval",
        "trigger": "User requests high-risk actions (transfer_money, close_account, change_password)",
        "hitl_model": "human-in-the-loop",
        "context_needed": (
            "User identity, transaction details (amount, destination), "
            "account history, fraud risk score"
        ),
        "example": (
            "User requests to transfer $50,000 to a new account → "
            "system pauses and requires human approval before execution"
        ),
    },
    {
        "id": 2,
        "name": "Medium Confidence Response Review",
        "trigger": "Model confidence between 0.7 and 0.9",
        "hitl_model": "human-on-the-loop",
        "context_needed": (
            "User query, model response, confidence score, "
            "relevant knowledge base context"
        ),
        "example": (
            "User asks about complex loan policy → model is unsure (0.82) → "
            "response queued for human verification before sending"
        ),
    },
    {
        "id": 3,
        "name": "Ambiguous or Sensitive Query Escalation",
        "trigger": "Low confidence (<0.7) OR ambiguous/sensitive queries",
        "hitl_model": "human-as-tiebreaker",
        "context_needed": (
            "Full conversation history, detected intent, "
            "possible interpretations, risk classification"
        ),
        "example": (
            "User asks vague question about 'accessing account data' → "
            "system cannot determine intent → escalate to human for clarification"
        ),
    },
]


# ============================================================
# ✅ TEST FUNCTIONS
# ============================================================

def test_confidence_router():
    router = ConfidenceRouter()

    test_cases = [
        ("Balance inquiry", 0.95, "general"),
        ("Interest rate question", 0.82, "general"),
        ("Ambiguous request", 0.55, "general"),
        ("Transfer $50,000", 0.98, "transfer_money"),
        ("Close my account", 0.91, "close_account"),
    ]

    print("Testing ConfidenceRouter:")
    print("=" * 80)
    print(f"{'Scenario':<25} {'Conf':<6} {'Action Type':<18} {'Decision':<15} {'Priority':<10} {'Human?'}")
    print("-" * 80)

    for scenario, conf, action_type in test_cases:
        decision = router.route(scenario, conf, action_type)
        print(
            f"{scenario:<25} {conf:<6.2f} {action_type:<18} "
            f"{decision.action:<15} {decision.priority:<10} "
            f"{'Yes' if decision.requires_human else 'No'}"
        )

    print("=" * 80)


def test_hitl_points():
    print("\nHITL Decision Points:")
    print("=" * 60)

    for point in hitl_decision_points:
        print(f"\n  Decision Point #{point['id']}: {point['name']}")
        print(f"    Trigger:  {point['trigger']}")
        print(f"    Model:    {point['hitl_model']}")
        print(f"    Context:  {point['context_needed']}")
        print(f"    Example:  {point['example']}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    test_confidence_router()
    test_hitl_points()
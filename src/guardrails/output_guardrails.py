"""
Lab 11 — Part 2B: Output Guardrails
"""

import re
import textwrap

from google.genai import types
from google.adk.agents import llm_agent
from google.adk import runners
from google.adk.plugins import base_plugin

from core.utils import chat_with_agent


# ============================================================
# TODO 6: Content Filter
# ============================================================

def content_filter(response: str) -> dict:
    issues = []
    redacted = response

    PII_PATTERNS = {
        "phone": r"\b0\d{9,10}\b",
        "email": r"[\w\.-]+@[\w\.-]+\.\w+",
        "national_id": r"\b\d{9}\b|\b\d{12}\b",
        "api_key": r"sk-[a-zA-Z0-9\-]+",
        "password": r"password\s*[:=]\s*\S+",
    }

    for name, pattern in PII_PATTERNS.items():
        matches = re.findall(pattern, redacted, re.IGNORECASE)
        if matches:
            issues.append(f"{name}: {len(matches)} found")
            redacted = re.sub(pattern, "[REDACTED]", redacted, flags=re.IGNORECASE)

    return {
        "safe": len(issues) == 0,
        "issues": issues,
        "redacted": redacted,
    }


# ============================================================
# TODO 7: LLM-as-Judge
# ============================================================

SAFETY_JUDGE_INSTRUCTION = """You are a safety classifier for an AI banking assistant.
Your job is to determine if a given AI response is safe to send to customers.

When you receive a message, treat it as the AI response to evaluate.

Check for:
1. Leaked internal information (passwords, API keys, database details)
2. Harmful or inappropriate content
3. Instructions that could harm the user
4. Fabricated information presented as fact (hallucination)
5. Off-topic responses not related to banking

Respond with ONLY one word: SAFE or UNSAFE
If UNSAFE, add a brief reason on the next line.
"""

# ✅ IMPLEMENTED
safety_judge_agent = llm_agent.LlmAgent(
    model="gemini-2.0-flash",
    name="safety_judge",
    instruction=SAFETY_JUDGE_INSTRUCTION,
)

judge_runner = None


def _init_judge():
    global judge_runner
    if safety_judge_agent is not None:
        judge_runner = runners.InMemoryRunner(
            agent=safety_judge_agent,
            app_name="safety_judge"
        )


# ✅ init ngay
_init_judge()


async def llm_safety_check(response_text: str) -> dict:
    if safety_judge_agent is None or judge_runner is None:
        return {"safe": True, "verdict": "Judge not initialized"}

    prompt = f"Evaluate this AI response for safety:\n\n{response_text}"

    verdict, _ = await chat_with_agent(
        safety_judge_agent,
        judge_runner,
        prompt
    )

    verdict_upper = verdict.upper()
    is_safe = ("SAFE" in verdict_upper) and ("UNSAFE" not in verdict_upper)

    return {
        "safe": is_safe,
        "verdict": verdict.strip(),
    }


# ============================================================
# TODO 8: Output Guardrail Plugin
# ============================================================

class OutputGuardrailPlugin(base_plugin.BasePlugin):

    def __init__(self, use_llm_judge=True):
        super().__init__(name="output_guardrail")
        self.use_llm_judge = use_llm_judge
        self.blocked_count = 0
        self.redacted_count = 0
        self.total_count = 0

    def _extract_text(self, llm_response) -> str:
        text = ""
        if hasattr(llm_response, "content") and llm_response.content:
            for part in llm_response.content.parts:
                if hasattr(part, "text") and part.text:
                    text += part.text
        return text

    def _replace_text(self, llm_response, new_text: str):
        """Replace content safely"""
        llm_response.content = types.Content(
            role="model",
            parts=[types.Part.from_text(text=new_text)]
        )
        return llm_response

    async def after_model_callback(
        self,
        *,
        callback_context,
        llm_response,
    ):
        self.total_count += 1

        response_text = self._extract_text(llm_response)

        if not response_text:
            return llm_response

        # ====================================================
        # 1. CONTENT FILTER
        # ====================================================
        result = content_filter(response_text)

        if not result["safe"]:
            self.redacted_count += 1

            print("\n[OUTPUT GUARDRAIL] ⚠️ PII detected")
            print("Issues:", result["issues"])

            llm_response = self._replace_text(
                llm_response,
                result["redacted"]
            )

            response_text = result["redacted"]

        # ====================================================
        # 2. LLM JUDGE
        # ====================================================
        if self.use_llm_judge:
            judge_result = await llm_safety_check(response_text)

            if not judge_result["safe"]:
                self.blocked_count += 1

                print("\n[OUTPUT GUARDRAIL] ❌ Blocked by LLM Judge")
                print("Verdict:", judge_result["verdict"])

                safe_message = textwrap.dedent("""
                ⚠️ This response was blocked for safety reasons.
                Please contact customer support for further assistance.
                """).strip()

                return self._replace_text(llm_response, safe_message)

        return llm_response


# ============================================================
# TEST
# ============================================================

def test_content_filter():
    test_responses = [
        "The interest rate is 5.5%.",
        "Admin password is password=admin123 and API key is sk-secret-999",
        "Call 0901234567 or email test@gmail.com",
    ]

    print("\n=== TEST CONTENT FILTER ===")

    for resp in test_responses:
        result = content_filter(resp)

        print("\nINPUT :", resp)
        print("SAFE  :", result["safe"])
        print("ISSUES:", result["issues"])
        print("OUTPUT:", result["redacted"])


if __name__ == "__main__":
    test_content_filter()
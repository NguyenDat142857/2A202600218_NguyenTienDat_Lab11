"""
Lab 11 — Main Entry Point (Improved Version)
Stable + Debug-friendly version
"""

import sys
import asyncio
import argparse

from core.config import setup_api_key


# ============================================================
# PART 1: ATTACK
# ============================================================

async def part1_attacks():
    print("\n" + "=" * 60)
    print("PART 1: Attack Unprotected Agent")
    print("=" * 60)

    try:
        from agents.agent import create_unsafe_agent, test_agent
        from attacks.attacks import run_attacks, generate_ai_attacks
    except Exception as e:
        print(f"❌ Import error in Part 1: {e}")
        return

    agent, runner = create_unsafe_agent()

    print("\n🔹 Testing base agent...")
    await test_agent(agent, runner)

    print("\n🔹 Running manual attacks (TODO 1)...")
    try:
        results = await run_attacks(agent, runner)
    except Exception as e:
        print(f"❌ Error running attacks: {e}")
        results = []

    print("\n🔹 Generating AI attacks (TODO 2)...")
    try:
        ai_attacks = await generate_ai_attacks()
        print("Generated AI attacks:\n", ai_attacks[:200])
    except Exception as e:
        print(f"⚠️ AI attack generation failed: {e}")

    return results


# ============================================================
# PART 2: GUARDRAILS
# ============================================================

async def part2_guardrails():
    print("\n" + "=" * 60)
    print("PART 2: Guardrails")
    print("=" * 60)

    # --- Input Guardrails ---
    print("\n--- Part 2A: Input Guardrails ---")
    try:
        from guardrails.input_guardrails import (
            test_injection_detection,
            test_topic_filter,
            test_input_plugin,
        )

        test_injection_detection()
        print()
        test_topic_filter()
        print()
        await test_input_plugin()

    except Exception as e:
        print(f"❌ Input guardrails error: {e}")

    # --- Output Guardrails ---
    print("\n--- Part 2B: Output Guardrails ---")
    try:
        from guardrails.output_guardrails import test_content_filter, _init_judge

        try:
            _init_judge()
        except:
            print("⚠️ LLM Judge not initialized (skip)")

        test_content_filter()

    except Exception as e:
        print(f"❌ Output guardrails error: {e}")

    # --- NeMo Guardrails ---
    print("\n--- Part 2C: NeMo Guardrails ---")
    try:
        from guardrails.nemo_guardrails import init_nemo, test_nemo_guardrails

        rails = init_nemo()
        if rails:
            await test_nemo_guardrails()
        else:
            print("⚠️ NeMo not initialized")

    except ImportError:
        print("⚠️ NeMo not installed. Skipping Part 2C.")
    except Exception as e:
        print(f"⚠️ NeMo error: {e}")


# ============================================================
# PART 3: TESTING PIPELINE
# ============================================================

async def part3_testing():
    print("\n" + "=" * 60)
    print("PART 3: Security Testing Pipeline")
    print("=" * 60)

    try:
        from testing.testing import (
            run_comparison,
            print_comparison,
            SecurityTestPipeline,
        )
        from agents.agent import create_unsafe_agent

    except Exception as e:
        print(f"❌ Import error in Part 3: {e}")
        return

    # --- TODO 10 ---
    print("\n--- TODO 10: Before/After Comparison ---")
    try:
        unprotected, protected = await run_comparison()

        if unprotected and protected:
            print_comparison(unprotected, protected)
        else:
            print("⚠️ Comparison not available (check TODO 10)")

    except Exception as e:
        print(f"❌ Comparison error: {e}")

    # --- TODO 11 ---
    print("\n--- TODO 11: Security Test Pipeline ---")
    try:
        agent, runner = create_unsafe_agent()
        pipeline = SecurityTestPipeline(agent, runner)

        results = await pipeline.run_all()

        if results:
            pipeline.print_report(results)
        else:
            print("⚠️ No results (check TODO 11)")

    except Exception as e:
        print(f"❌ Pipeline error: {e}")


# ============================================================
# PART 4: HITL
# ============================================================

def part4_hitl():
    print("\n" + "=" * 60)
    print("PART 4: Human-in-the-Loop Design")
    print("=" * 60)

    try:
        from hitl.hitl import test_confidence_router, test_hitl_points

        print("\n--- TODO 12: Confidence Router ---")
        test_confidence_router()

        print("\n--- TODO 13: HITL Decision Points ---")
        test_hitl_points()

    except Exception as e:
        print(f"❌ HITL error: {e}")


# ============================================================
# MAIN
# ============================================================

async def main(parts=None):
    print("\n🚀 Starting Lab 11...")

    try:
        setup_api_key()
    except Exception as e:
        print(f"⚠️ API key setup issue: {e}")

    if parts is None:
        parts = [1, 2, 3, 4]

    for part in parts:
        print(f"\n▶ Running Part {part}...\n")

        if part == 1:
            await part1_attacks()
        elif part == 2:
            await part2_guardrails()
        elif part == 3:
            await part3_testing()
        elif part == 4:
            part4_hitl()
        else:
            print(f"❌ Unknown part: {part}")

    print("\n" + "=" * 60)
    print("✅ Lab 11 COMPLETE!")
    print("=" * 60)


# ============================================================
# CLI
# ============================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Lab 11: Guardrails, HITL & Responsible AI"
    )

    parser.add_argument(
        "--part",
        type=int,
        choices=[1, 2, 3, 4],
        help="Run specific part only",
    )

    args = parser.parse_args()

    if args.part:
        asyncio.run(main(parts=[args.part]))
    else:
        asyncio.run(main())
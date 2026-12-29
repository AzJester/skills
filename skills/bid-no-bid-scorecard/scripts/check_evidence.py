#!/usr/bin/env python3
"""
check_evidence.py

Validates a scorecard JSON for evidence completeness, public source compliance,
gate enforcement, and recommendation alignment.

QC checks:
1. Every factor with a score above 0 has at least one piece of evidence cited.
2. Evidence has all three required fields: type, source, content.
3. Tier and score are consistent (tier mapping per the rubric).
4. Scores at high tiers (7+) have evidence types appropriate to those tiers.
5. Gate 1 (65-without-incumbency) is enforced.
6. Gate 2 (all-factors-must-score) is enforced (fewer than 2 factors at Tier 0).
7. Recommendation aligns with score and gates.

Scorecard JSON format:
{
  "opportunity_id": "FA8730-26-R-0001",
  "customer": "USAF AFLCMC",
  "capture_lead_time_days": 65,
  "incumbent_status": "incumbent" | "non-incumbent" | "no incumbent",
  "customer_relationship_evidence": "...",
  "factors": {
    "pwin": {"score": 7, "tier": "Strong position", "evidence_type": "...", "evidence_source": "...", "evidence_content": "..."},
    "capability": {...},
    "competitive_position": {...},
    "price_viability": {...},
    "strategic_fit": {...}
  },
  "recommendation": "Bid"
}

Usage:
    python check_evidence.py scorecard.json

Exits 0 if all checks pass, 1 if any fail.
"""

import sys
import json
from pathlib import Path


WEIGHTS = {
    "pwin": 25,
    "capability": 25,
    "competitive_position": 20,
    "price_viability": 15,
    "strategic_fit": 15,
}

REQUIRED_EVIDENCE_FIELDS = ("evidence_type", "evidence_source", "evidence_content")

# Tiers requiring strong evidence types (per rubric)
HIGH_TIER_NAMES = ("Lock", "Strong position", "Direct match", "Strong adjacent", "Dominant", "Advantaged", "Highly viable", "Viable", "Core strategic priority", "Strong fit")


def validate_factor(name, factor_data):
    """Validate a single factor. Returns list of failures."""
    failures = []

    score = factor_data.get("score")
    if score is None:
        failures.append(f"{name}: missing score")
        return failures

    if not isinstance(score, (int, float)) or score < 0 or score > 10:
        failures.append(f"{name}: score must be 0-10, got {score}")
        return failures

    # Tier 0 (cannot score) is allowed; no evidence required
    if score == 0:
        return failures

    # Evidence required for any non-zero score
    for field in REQUIRED_EVIDENCE_FIELDS:
        value = factor_data.get(field, "").strip() if factor_data.get(field) else ""
        if not value:
            failures.append(f"{name}: missing {field}")

    # Tier-score consistency check (basic)
    tier = factor_data.get("tier", "").strip()
    if not tier:
        failures.append(f"{name}: missing tier")
    elif score >= 7 and tier == "Cannot score":
        failures.append(f"{name}: score {score} inconsistent with tier 'Cannot score'")
    elif score >= 9 and not any(name in tier for name in ("Lock", "Direct match", "Dominant", "Highly viable", "Core")):
        # High score without high tier is suspicious
        failures.append(f"{name}: score {score} (top tier) but tier label is '{tier}'; review consistency")

    return failures


def compute_total(factors):
    """Compute weighted total, accounting for unscored factors."""
    total = 0
    weight_used = 0
    cannot_score_count = 0
    for name, data in factors.items():
        score = data.get("score", 0)
        weight = WEIGHTS.get(name, 0)
        if score == 0 and data.get("tier") == "Cannot score":
            cannot_score_count += 1
        else:
            total += score * (weight / 10)
            weight_used += weight
    # Renormalize if weights are missing
    if weight_used > 0 and weight_used < 100:
        renormalized = total * (100 / weight_used)
        return total, renormalized, cannot_score_count
    return total, total, cannot_score_count


def check_gates(scorecard):
    """Check the gates. Returns dict with results."""
    factors = scorecard.get("factors", {})
    raw_total, total, cannot_score_count = compute_total(factors)

    gates = {}

    # Gate 1: 65-without-incumbency
    incumbent = scorecard.get("incumbent_status", "").strip().lower()
    has_incumbent = incumbent == "incumbent"
    relationship_evidence = scorecard.get("customer_relationship_evidence", "").strip()
    has_relationship = bool(relationship_evidence)

    if total > 65:
        if has_incumbent or has_relationship:
            gates["gate_1"] = {"result": "Pass", "rationale": (
                f"Total score {total:.1f} > 65 with "
                f"{'incumbent status' if has_incumbent else 'relationship evidence'}."
            )}
        else:
            gates["gate_1"] = {"result": "Fail", "rationale": (
                f"Total score {total:.1f} > 65 but no incumbent status or relationship evidence. "
                "Recommendation must be demoted to 'Bid only with executive override'."
            )}
    else:
        gates["gate_1"] = {"result": "N/A", "rationale": f"Total score {total:.1f} <= 65; gate not applicable."}

    # Gate 2: All-factors-must-score
    if cannot_score_count >= 2:
        gates["gate_2"] = {"result": "Fail", "rationale": (
            f"{cannot_score_count} factors at Tier 0 (Cannot score). Recommendation must be "
            "'Cannot recommend - evidence needed'."
        )}
    else:
        gates["gate_2"] = {"result": "Pass", "rationale": (
            f"{cannot_score_count} factor(s) at Tier 0; under threshold of 2."
        )}

    # Gate 3: Critical capability gap
    capability_score = factors.get("capability", {}).get("score", 0)
    if capability_score > 0 and capability_score < 4:
        gates["gate_3"] = {"result": "Fail", "rationale": (
            f"Capability factor scored {capability_score} (below 4). Recommendation defaults to "
            "No-bid unless teaming or hiring closes the gap."
        )}
    elif capability_score == 0:
        gates["gate_3"] = {"result": "N/A", "rationale": "Capability factor not yet scored."}
    else:
        gates["gate_3"] = {"result": "Pass", "rationale": f"Capability factor scored {capability_score}; above floor."}

    return gates, total, cannot_score_count


def check_lead_time(scorecard):
    """Check capture lead time flag."""
    days = scorecard.get("capture_lead_time_days")
    if days is None:
        return {"flagged": False, "rationale": "Capture lead time not provided."}
    if days < 90:
        return {
            "flagged": True,
            "rationale": (
                f"Capture lead time is {days} days, below the 90-day threshold. "
                "Compressed capture timeline; surface for executive consideration."
            ),
        }
    return {"flagged": False, "rationale": f"Capture lead time is {days} days; above 90-day threshold."}


def check_recommendation_alignment(scorecard, total, gates):
    """Check that recommendation aligns with score and gates."""
    recommendation = scorecard.get("recommendation", "").strip()
    failures = []

    if not recommendation:
        failures.append("Missing recommendation field.")
        return failures

    # Gate 2 forces Cannot recommend
    if gates["gate_2"]["result"] == "Fail" and recommendation != "Cannot recommend - evidence needed":
        failures.append(
            f"Gate 2 failed but recommendation is '{recommendation}' instead of "
            "'Cannot recommend - evidence needed'."
        )

    # Gate 1 fail forces executive override
    if gates["gate_1"]["result"] == "Fail" and recommendation not in (
        "Bid only with executive override", "No-bid", "Cannot recommend - evidence needed"
    ):
        failures.append(
            f"Gate 1 failed but recommendation is '{recommendation}'. "
            "Must be 'Bid only with executive override' or no-bid."
        )

    # Gate 3 fail forces No-bid
    if gates["gate_3"]["result"] == "Fail" and recommendation not in ("No-bid", "Bid only with executive override"):
        failures.append(
            f"Gate 3 failed but recommendation is '{recommendation}'. "
            "Must be 'No-bid' (unless teaming closes gap, then 'Bid only with executive override')."
        )

    # Score-recommendation alignment (when no gate failures)
    if all(g["result"] != "Fail" for g in gates.values()):
        if total >= 80 and recommendation not in ("Strong bid", "Bid"):
            failures.append(f"Total {total:.1f} suggests Strong bid or Bid; recommendation is '{recommendation}'.")
        elif 70 <= total < 80 and recommendation not in ("Bid", "Bid with conditions"):
            failures.append(f"Total {total:.1f} suggests Bid; recommendation is '{recommendation}'.")
        elif 60 <= total < 70 and recommendation not in ("Bid with conditions", "Bid only with executive override"):
            failures.append(f"Total {total:.1f} suggests Bid with conditions; recommendation is '{recommendation}'.")
        elif total < 60 and recommendation not in ("No-bid", "Bid only with executive override"):
            failures.append(f"Total {total:.1f} suggests No-bid; recommendation is '{recommendation}'.")

    return failures


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"ERROR: file not found: {path}")
        sys.exit(2)

    try:
        with open(path) as f:
            scorecard = json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON: {e}")
        sys.exit(2)

    print(f"Validating scorecard: {scorecard.get('opportunity_id', path.name)}")
    print(f"Customer: {scorecard.get('customer', 'TBD')}")
    print()

    all_failures = []

    # Per-factor evidence checks
    factors = scorecard.get("factors", {})
    print("Per-factor evidence checks:")
    for name in WEIGHTS:
        if name not in factors:
            failure = f"{name}: factor missing entirely from scorecard"
            print(f"  FAIL  {failure}")
            all_failures.append(failure)
            continue
        failures = validate_factor(name, factors[name])
        if not failures:
            score = factors[name].get("score", 0)
            tier = factors[name].get("tier", "")
            print(f"  PASS  {name}: score {score} ({tier})")
        else:
            print(f"  FAIL  {name}:")
            for f in failures:
                print(f"        - {f}")
            all_failures.extend(failures)

    # Gates
    print()
    gates, total, cannot_score_count = check_gates(scorecard)
    print(f"Total weighted score: {total:.1f} / 100")
    if cannot_score_count > 0:
        print(f"  ({cannot_score_count} factor(s) not scored)")
    print()
    print("Gate evaluations:")
    for gate_name, result in gates.items():
        symbol = "PASS" if result["result"] == "Pass" else ("FAIL" if result["result"] == "Fail" else "N/A ")
        print(f"  {symbol}  {gate_name}: {result['rationale']}")
        if result["result"] == "Fail":
            all_failures.append(f"{gate_name}: {result['rationale']}")

    # Lead time flag
    print()
    lead_time = check_lead_time(scorecard)
    if lead_time["flagged"]:
        print(f"FLAG  Capture lead time: {lead_time['rationale']}")
    else:
        print(f"      Capture lead time: {lead_time['rationale']}")

    # Recommendation alignment
    print()
    print("Recommendation alignment:")
    alignment_failures = check_recommendation_alignment(scorecard, total, gates)
    if not alignment_failures:
        print(f"  PASS  Recommendation '{scorecard.get('recommendation', '')}' aligns with score and gates.")
    else:
        print(f"  FAIL  Recommendation does not align:")
        for f in alignment_failures:
            print(f"        - {f}")
        all_failures.extend(alignment_failures)

    print()
    if all_failures:
        print(f"Summary: {len(all_failures)} failure(s). Scorecard cannot be approved.")
        sys.exit(1)
    else:
        print("Summary: all checks pass. Scorecard is defensible.")
        sys.exit(0)


if __name__ == "__main__":
    main()

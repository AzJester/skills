#!/usr/bin/env python3
"""
check_evidence_completeness.py

Validates a structured capture plan JSON for evidence completeness, theme-to-hot-button
traceability, gap-to-action coverage, and source-selection-sensitive content patterns.

Input JSON format (abbreviated):
{
  "opportunity_id": "AFLCMC-FA8730-26",
  "customer": "USAF AFLCMC",
  "capture_lead": "Sarah Chen",
  "version": "v1.0",
  "hot_buttons": [
    {"id": "HB-001", "description": "...", "source": "...", "intensity": "Critical", "validation_status": "validated"}
  ],
  "competitors": [
    {"id": "C-001", "name": "...", "claims": [{"text": "...", "source": "..."}]}
  ],
  "gaps": [
    {"id": "G-001", "description": "...", "remediation": "...", "owner": "...", "target_date": "...", "linked_action_id": "A-005"}
  ],
  "themes": [
    {"id": "T-001", "title": "...", "hot_button_id": "HB-001", "validation_status": "hypothesized"}
  ],
  "actions": [
    {"id": "A-001", "description": "...", "owner": "...", "target_date": "...", "status": "..."}
  ]
}

Usage:
    python check_evidence_completeness.py capture_plan.json
"""

import sys
import json
import re
import argparse
from pathlib import Path


# Patterns that suggest source-selection-sensitive content
SS_SENSITIVE_PATTERNS = [
    (r"\bsource\s+selection\s+plan\b", "Reference to source selection plan"),
    (r"\bevaluation\s+criteria\s+(?:not|haven't|hasn't)\s+(?:yet\s+)?(?:been\s+)?released\b", "Reference to unreleased evaluation criteria"),
    (r"\bcompetitor\s+(?:will|is\s+going\s+to)\s+bid\s+\$", "Confident claim about competitor pricing"),
    (r"\bcompetitor['\u2019]s\s+proposal\s+(?:contains|includes|says)\b", "Claim about competitor proposal content"),
    (r"\bI\s+was\s+told\s+(?:by|that)\b", "Unverified hearsay"),
    (r"\bformer\s+employee\b", "Possible NDA-restricted disclosure (former employee reference)"),
    (r"\binsider\s+(?:source|information|knowledge)\b", "Insider source reference"),
    (r"\binformal\s+conversation\b", "Informal conversation as source"),
    (r"\bNDA[- ]restricted\b", "NDA-restricted content explicitly cited"),
    (r"\bproprietary\s+(?:information|data|knowledge)\b", "Proprietary information reference"),
]

# Patterns that suggest weak/generic sourcing
WEAK_SOURCE_PATTERNS = [
    r"^\s*industry\s+(?:research|knowledge|buzz)\s*$",
    r"^\s*we\s+heard\s*$",
    r"^\s*(?:my|our)\s+understanding\s+is\b",
    r"^\s*I\s+believe\b",
    r"^\s*(?:everyone|people)\s+(?:knows|says)\b",
    r"^\s*(?:per\s+)?conversations\s+with\s+(?:industry|partners|colleagues)\s*$",
    r"^\s*based\s+on\s+(?:our|my)\s+experience\s*$",
]


def check_hot_buttons(data):
    """Check that hot buttons have descriptions, sources, and validation status."""
    findings = []
    for hb in data.get("hot_buttons", []):
        hb_id = hb.get("id", "?")
        if not hb.get("description"):
            findings.append(f"{hb_id}: missing description")
        if not hb.get("source"):
            findings.append(f"{hb_id}: missing source citation")
        if not hb.get("validation_status"):
            findings.append(f"{hb_id}: missing validation status")
    return findings


def check_competitor_claims(data):
    """Check that competitor claims have public sources and don't trigger SS-sensitive patterns."""
    unsourced = []
    weak_sourced = []
    ss_sensitive = []
    for comp in data.get("competitors", []):
        comp_id = comp.get("id", "?")
        comp_name = comp.get("name", "?")
        for i, claim in enumerate(comp.get("claims", [])):
            claim_text = claim.get("text", "")
            source = claim.get("source", "").strip()
            if not source:
                unsourced.append(f"{comp_id} ({comp_name}) claim #{i+1}: '{claim_text[:80]}' - no source")
                continue
            # Check for weak source patterns
            for pattern in WEAK_SOURCE_PATTERNS:
                if re.search(pattern, source, re.IGNORECASE):
                    weak_sourced.append(f"{comp_id} ({comp_name}) claim #{i+1}: source '{source}' is generic")
                    break
            # Check for SS-sensitive patterns in either claim text or source
            combined = f"{claim_text} {source}"
            for pattern, description in SS_SENSITIVE_PATTERNS:
                if re.search(pattern, combined, re.IGNORECASE):
                    ss_sensitive.append(f"{comp_id} ({comp_name}) claim #{i+1}: {description} - '{claim_text[:80]}'")
                    break
    return unsourced, weak_sourced, ss_sensitive


def check_gaps(data):
    """Check that gaps have remediation, owner, target date, and linked action."""
    findings = []
    actions_by_id = {a.get("id"): a for a in data.get("actions", [])}
    for gap in data.get("gaps", []):
        gap_id = gap.get("id", "?")
        if not gap.get("description"):
            findings.append(f"{gap_id}: missing description")
        remediation = gap.get("remediation", "").strip()
        if not remediation:
            findings.append(f"{gap_id}: missing remediation")
        elif remediation.upper() in ("TBD", "TO BE DETERMINED", "PENDING"):
            findings.append(f"{gap_id}: remediation is TBD - needs resolution before capture review")
        if not gap.get("owner"):
            findings.append(f"{gap_id}: missing remediation owner")
        if not gap.get("target_date"):
            findings.append(f"{gap_id}: missing target completion date")
        linked_action = gap.get("linked_action_id")
        if not linked_action:
            findings.append(f"{gap_id}: no linked action ID")
        elif linked_action not in actions_by_id:
            findings.append(f"{gap_id}: linked action '{linked_action}' not in action plan")
    return findings


def check_themes(data):
    """Check that themes cite hot buttons that exist."""
    findings = []
    hb_ids = {hb.get("id") for hb in data.get("hot_buttons", [])}
    for theme in data.get("themes", []):
        theme_id = theme.get("id", "?")
        hb_ref = theme.get("hot_button_id")
        validation = theme.get("validation_status", "").lower()
        if not hb_ref:
            if validation != "speculative":
                findings.append(f"{theme_id}: no hot button reference (and not marked speculative)")
        elif hb_ref not in hb_ids:
            findings.append(f"{theme_id}: cites hot button '{hb_ref}' which is not in the hot buttons list")
        else:
            # Find the referenced hot button and check its validation status
            for hb in data.get("hot_buttons", []):
                if hb.get("id") == hb_ref:
                    hb_validation = hb.get("validation_status", "").lower()
                    if "inferred" in hb_validation or "speculat" in hb_validation:
                        if validation != "speculative":
                            findings.append(
                                f"{theme_id}: anchored to hot button '{hb_ref}' which is {hb.get('validation_status')}; "
                                f"theme should be marked speculative until hot button is validated"
                            )
                    break
    return findings


def check_actions(data):
    """Check that actions have required fields."""
    findings = []
    for action in data.get("actions", []):
        action_id = action.get("id", "?")
        if not action.get("description"):
            findings.append(f"{action_id}: missing description")
        if not action.get("owner"):
            findings.append(f"{action_id}: missing owner")
        if not action.get("target_date"):
            findings.append(f"{action_id}: missing target date")
        if not action.get("status"):
            findings.append(f"{action_id}: missing status")
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture_plan_json", help="Path to capture plan JSON")
    args = parser.parse_args()

    path = Path(args.capture_plan_json)
    if not path.exists():
        print(f"ERROR: file not found: {path}")
        sys.exit(2)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON: {e}")
        sys.exit(2)

    print(f"Capture Plan QC: {path.name}")
    print(f"Opportunity: {data.get('opportunity_id', 'unknown')}")
    print(f"Capture Lead: {data.get('capture_lead', 'unknown')}")
    print(f"Version: {data.get('version', 'unknown')}")
    print()

    total_failures = 0

    # Check 1: Hot buttons
    print("Check 1: Hot button completeness")
    findings = check_hot_buttons(data)
    if not findings:
        print(f"  PASS: {len(data.get('hot_buttons', []))} hot button(s) all have description, source, validation status.")
    else:
        print(f"  FAIL: {len(findings)} issue(s):")
        for f in findings[:10]:
            print(f"    - {f}")
        total_failures += len(findings)
    print()

    # Check 2: Competitor claims
    print("Check 2: Competitor source compliance")
    unsourced, weak_sourced, ss_sensitive = check_competitor_claims(data)
    issues = len(unsourced) + len(weak_sourced) + len(ss_sensitive)
    if issues == 0:
        total_claims = sum(len(c.get("claims", [])) for c in data.get("competitors", []))
        print(f"  PASS: {total_claims} competitor claim(s) all have acceptable public-source citations.")
    else:
        if unsourced:
            print(f"  FAIL: {len(unsourced)} unsourced competitor claim(s):")
            for f in unsourced[:5]:
                print(f"    - {f}")
        if weak_sourced:
            print(f"  FAIL: {len(weak_sourced)} weak/generic source(s):")
            for f in weak_sourced[:5]:
                print(f"    - {f}")
        if ss_sensitive:
            print(f"  CRITICAL: {len(ss_sensitive)} potentially source-selection-sensitive pattern(s):")
            for f in ss_sensitive[:5]:
                print(f"    - {f}")
        total_failures += issues
    print()

    # Check 3: Gap coverage
    print("Check 3: Gap-to-action coverage")
    findings = check_gaps(data)
    if not findings:
        print(f"  PASS: {len(data.get('gaps', []))} gap(s) all have remediation, owner, target date, and linked action.")
    else:
        print(f"  FAIL: {len(findings)} issue(s):")
        for f in findings[:10]:
            print(f"    - {f}")
        total_failures += len(findings)
    print()

    # Check 4: Theme-to-hot-button traceability
    print("Check 4: Theme-to-hot-button traceability")
    findings = check_themes(data)
    if not findings:
        print(f"  PASS: {len(data.get('themes', []))} theme(s) all properly anchored.")
    else:
        print(f"  FAIL: {len(findings)} issue(s):")
        for f in findings[:10]:
            print(f"    - {f}")
        total_failures += len(findings)
    print()

    # Check 5: Action plan completeness
    print("Check 5: Action plan completeness")
    findings = check_actions(data)
    if not findings:
        print(f"  PASS: {len(data.get('actions', []))} action(s) all have description, owner, target date, status.")
    else:
        print(f"  FAIL: {len(findings)} issue(s):")
        for f in findings[:10]:
            print(f"    - {f}")
        total_failures += len(findings)
    print()

    print("---")
    if total_failures > 0:
        print(f"Summary: {total_failures} finding(s). Address before capture review.")
        sys.exit(1)
    else:
        print("Summary: all checks passed.")
        print("Note: this script validates structural completeness. It does not verify that source citations")
        print("are actually public-source accessible; that requires human review.")
        sys.exit(0)


if __name__ == "__main__":
    main()

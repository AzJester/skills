#!/usr/bin/env python3
"""
validate_themes.py

Validates a theme JSON against the skill's QC rules:
1. Discriminator validity: every theme classified as Discriminator has both
   conditions documented (customer_values=Yes AND competitor_lacks=Yes) with
   evidence cited.
2. Newman completeness: every theme has all four components (feature, benefit,
   proof, discriminator) populated.
3. Litmus test: every theme has a litmus test result; failures are flagged.
4. Source compliance: every competitor claim has a public-source citation.
5. Hot button traceability: every theme references at least one stated hot
   button.

Theme JSON format:
{
  "solicitation": "FA8730-26-R-0001",
  "agency": "USAF AFLCMC",
  "section": "Volume I Technical",
  "themes": [
    {
      "id": "T-001",
      "title": "...",
      "feature": "...",
      "benefit": "...",
      "proof": "...",
      "discriminator": "...",
      "short_form": "...",
      "classification": "Discriminator",
      "ost_category": "Discriminator theme",
      "hot_button": "Program timeline pressure",
      "customer_values": "Yes",
      "customer_values_evidence": "Section M.4.b states timeline is critical...",
      "competitor_lacks": "Yes",
      "competitor_lacks_evidence": "Per CMMC marketplace public data...",
      "competitor_source": "https://cmmc-ab.org/marketplace",
      "litmus_test": "Pass",
      "litmus_notes": "Continuous certification through three audit cycles..."
    }
  ]
}

Usage:
    python validate_themes.py themes.json

Exits 0 if all themes pass QC, 1 if any fail.
"""

import sys
import json
from pathlib import Path


def validate_theme(theme):
    """Run all QC checks against a single theme. Returns list of failures."""
    failures = []
    theme_id = theme.get("id", "UNKNOWN")

    # Newman completeness
    for component in ("feature", "benefit", "proof", "discriminator"):
        value = theme.get(component, "").strip()
        if not value:
            failures.append(f"{theme_id}: missing Newman component '{component}'")

    short_form = theme.get("short_form", "").strip()
    if not short_form:
        failures.append(f"{theme_id}: missing short_form")

    # Discriminator validity (only checked if classified as Discriminator)
    classification = theme.get("classification", "").strip()
    if classification == "Discriminator":
        cv = theme.get("customer_values", "").strip()
        cl = theme.get("competitor_lacks", "").strip()
        if cv != "Yes":
            failures.append(
                f"{theme_id}: classified as Discriminator but customer_values is "
                f"'{cv}' (must be 'Yes')"
            )
        if cl != "Yes":
            failures.append(
                f"{theme_id}: classified as Discriminator but competitor_lacks is "
                f"'{cl}' (must be 'Yes')"
            )
        cv_evidence = theme.get("customer_values_evidence", "").strip()
        if not cv_evidence:
            failures.append(
                f"{theme_id}: classified as Discriminator but customer_values_evidence is empty"
            )
        cl_evidence = theme.get("competitor_lacks_evidence", "").strip()
        if not cl_evidence:
            failures.append(
                f"{theme_id}: classified as Discriminator but competitor_lacks_evidence is empty"
            )

    # Source compliance (any theme with competitor claims needs a source)
    cl = theme.get("competitor_lacks", "").strip()
    if cl in ("Yes", "Mixed"):
        source = theme.get("competitor_source", "").strip()
        if not source:
            failures.append(
                f"{theme_id}: competitor_lacks is '{cl}' but no competitor_source provided"
            )

    # Hot button traceability
    hot_button = theme.get("hot_button", "").strip()
    if not hot_button:
        failures.append(f"{theme_id}: no hot_button referenced")

    # Litmus test
    litmus = theme.get("litmus_test", "").strip()
    if not litmus:
        failures.append(f"{theme_id}: missing litmus_test result")
    elif litmus == "Fail":
        failures.append(f"{theme_id}: FAILS litmus test - rewrite or demote")
    elif litmus == "Flag for review":
        failures.append(
            f"{theme_id}: litmus test FLAGGED for capture manager review"
        )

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
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON: {e}")
        sys.exit(2)

    themes = data.get("themes", [])
    if not themes:
        print("No themes found in input.")
        sys.exit(0)

    print(f"Validating {len(themes)} theme(s) from {path.name}")
    print(f"Solicitation: {data.get('solicitation', 'TBD')}")
    print(f"Section: {data.get('section', 'TBD')}")
    print()

    all_failures = []
    for theme in themes:
        failures = validate_theme(theme)
        theme_id = theme.get("id", "UNKNOWN")
        title = theme.get("title", "")
        if not failures:
            print(f"  PASS  {theme_id} {title}")
        else:
            print(f"  FAIL  {theme_id} {title}")
            for f in failures:
                print(f"        - {f}")
            all_failures.extend(failures)

    print()
    print(f"Summary: {len(themes) - len(set(f.split(':')[0] for f in all_failures))} themes pass")
    print(f"         {len(set(f.split(':')[0] for f in all_failures))} themes have failures")
    print(f"         {len(all_failures)} total failure(s)")

    if all_failures:
        print()
        print("Themes with failures cannot move into storyboards until resolved.")
        print("Address the issues above and re-run validation.")
        sys.exit(1)
    else:
        print()
        print("All themes pass QC. Approved for storyboard integration.")
        sys.exit(0)


if __name__ == "__main__":
    main()

# RCA, DMAIC, and DMADV Reference

Phase-and-tool maps per method, the scoring math (FMEA RPN, Pareto), tool definitions, and the JSON schema the build script reads.

## Contents
1. Phase-and-tool map by method
2. RCA tools (5 Whys, fishbone, Pareto)
3. FMEA and RPN
4. SIPOC, measurement plan, control plan
5. Tollgates
6. JSON spec (complete example)

---

## 1. Phase-and-tool map by method

The script renders whatever phases the spec lists, in order. Use these canonical phases and attach the tools shown.

**RCA** (fast cause diagnosis):
1. Define - problem statement, impact, scope. Tool: problem statement.
2. Explore Causes - brainstorm and structure causes. Tools: 5 Whys, fishbone (Ishikawa).
3. Prioritize - focus on the vital few. Tool: Pareto.
4. Verify - confirm causes with evidence/data. Tool: verified root-cause list.
5. Countermeasure - fix and prevent recurrence. Tool: countermeasure/action table.

**DMAIC** (improve an existing process):
1. Define - charter, problem/goal, scope, customer CTQs. Tools: charter, SIPOC, CTQ.
2. Measure - baseline the current state. Tools: measurement plan, baseline metrics, data-collection.
3. Analyze - find and verify root causes. Tools: 5 Whys, fishbone, Pareto, FMEA, hypothesis tests.
4. Improve - design, pilot, and implement solutions. Tools: solution list, pilot plan, before/after.
5. Control - sustain the gain. Tools: control plan, monitoring dashboard, response plan.

**DMADV** (design a new process/product/service):
1. Define - goals, scope, customer needs. Tools: charter, VoC.
2. Measure - quantify CTQs and targets. Tools: CTQ tree, requirement targets.
3. Analyze - concepts and capability gaps. Tools: concept options, gap analysis, FMEA (design).
4. Design - detailed design to meet CTQs. Tools: design spec, process map, design FMEA.
5. Verify - pilot and validate against CTQs. Tools: pilot/verification plan, results vs target, control handoff.

---

## 2. RCA tools

**5 Whys**: an ordered chain. Each entry answers "why" of the previous. Stop when the answer is a controllable cause (policy, design, missing control), not another symptom. Aim for a chain that ends in something you can act on, typically 4-6 links. Do not pad to exactly five; depth beats ceremony.

**Fishbone (Ishikawa)**: candidate causes grouped by category so the search is exhaustive. Standard categories (the 6 Ms), adapt as needed:
- People (Man), Process (Method), Machine/Technology, Material, Measurement, Environment (Mother Nature).
For services, People / Process / Policy / Place / Product / Promotion is a common alternative. List real candidate causes under each; empty categories are fine.

**Pareto**: rank causes by frequency or cost count, descending. Cumulative percentage identifies the vital few that clear roughly 80% of the problem. The build script sorts, cumulates, and draws a bar-plus-cumulative-line chart; you supply `{cause, count}` pairs.

---

## 3. FMEA and RPN

Failure Mode and Effects Analysis rates each failure mode on three 1-10 scales:
- **Severity (S)**: how bad the effect is (10 = catastrophic / safety, 1 = trivial).
- **Occurrence (O)**: how often the cause happens (10 = constant, 1 = remote).
- **Detection (D)**: how likely current controls catch it BEFORE impact (10 = no chance of detection, 1 = certain to catch). Note the inversion: high D is bad.

```
RPN = S x O x D          # range 1 .. 1000
```

Priority bands (defaults, configurable): High RPN >= 200, Medium 100-199, Low < 100. Beyond raw RPN, treat any high-Severity + high-Detection (hard to catch) mode as a priority even if Occurrence is low: a rare, severe, invisible failure is exactly what FMEA exists to surface. Each mode should carry a recommended action for the high and medium bands.

---

## 4. SIPOC, measurement plan, control plan

**SIPOC**: a one-view process scope. Suppliers -> Inputs -> Process (5-7 high-level steps) -> Outputs -> Customers. Built in Define to agree boundaries before measuring.

**Measurement plan**: for each metric, the operational definition, data source, sample/frequency, and who collects it. Prevents arguing about numbers later.

**Control plan**: for each metric to hold, the target/spec, the monitoring method, the frequency, the owner, and the reaction if it breaches. This is what makes an improvement stick.

---

## 5. Tollgates

Each phase names what it must prove to advance. Suggested gates:
- Define: problem statement is specific and measurable; scope and charter agreed.
- Measure: baseline is trustworthy (validated measurement system); data represents the real process.
- Analyze: root causes are verified with evidence, not asserted.
- Improve / Design: solution/design is piloted and shown to beat baseline / meet CTQs.
- Control / Verify: control plan is live and owners assigned; gains are holding.

Mark each phase's gate `met` true/false so the walkthrough flags anything advancing prematurely.

---

## 6. JSON spec

`phases` is an ordered list; the script renders them in sequence. Any phase may carry tool blocks (`sipoc`, `five_whys`, `fishbone`, `pareto`, `fmea`, `control_plan`, `measurement_plan`, `tables`). Include only what applies.

```json
{
  "meta": {
    "project": "Reduce late shipments",
    "problem": "12% of shipments miss the promised delivery date, up from 5% in FY24.",
    "method": "dmaic",
    "owner": "Ops Excellence",
    "date": "2026-07-07",
    "goal": "Cut late-shipment rate from 12% to under 5% within two quarters."
  },
  "settings": {"rpn_high": 200, "rpn_medium": 100},
  "charter": {
    "business_case": "Late shipments drive churn and expedited-freight cost (~$1.4M/yr).",
    "goal": "Late-shipment rate < 5% by Q4; expedite cost down 40%.",
    "scope_in": ["Domestic parcel", "Regional DCs"],
    "scope_out": ["International freight"],
    "team": [{"name": "A. Rivera", "role": "Sponsor"}, {"name": "J. Okafor", "role": "Black Belt"}],
    "ctqs": ["On-time delivery %", "Order-to-ship cycle time"]
  },
  "phases": [
    {
      "name": "Define",
      "objective": "Agree the problem, scope, and customer requirements.",
      "activities": ["Drafted charter", "Mapped process at SIPOC level", "Confirmed CTQs with sales"],
      "findings": ["Problem concentrated in two regional DCs"],
      "gate": "Charter signed; scope agreed.",
      "gate_met": true,
      "sipoc": {
        "suppliers": ["Carriers", "Warehouse staff", "OMS"],
        "inputs": ["Orders", "Inventory", "Carrier capacity"],
        "process": ["Receive order", "Allocate stock", "Pick/pack", "Manifest", "Ship"],
        "outputs": ["Shipped parcel", "Tracking event"],
        "customers": ["End customer", "Retail partners"]
      }
    },
    {
      "name": "Measure",
      "objective": "Baseline on-time performance and cycle time.",
      "activities": ["Pulled 6 months of shipment data", "Validated timestamp accuracy"],
      "findings": ["Baseline on-time 88%; DC-2 at 79%"],
      "gate": "Baseline validated and representative.",
      "gate_met": true,
      "measurement_plan": [
        {"metric": "On-time delivery %", "definition": "Delivered <= promised date", "source": "Carrier API", "frequency": "Daily", "owner": "Data team"},
        {"metric": "Order-to-ship hours", "definition": "Order receipt to manifest", "source": "OMS", "frequency": "Daily", "owner": "Data team"}
      ]
    },
    {
      "name": "Analyze",
      "objective": "Find and verify the root causes of lateness.",
      "activities": ["Ran 5 Whys on DC-2", "Built fishbone", "Pareto on delay reasons", "Design FMEA on dispatch"],
      "findings": ["Most delay hours trace to late carrier pickup and re-pick errors"],
      "gate": "Root causes verified with data.",
      "gate_met": true,
      "five_whys": [
        "Why are shipments late? Parcels miss the carrier pickup cutoff.",
        "Why do they miss cutoff? Manifesting finishes after the truck arrives.",
        "Why does manifesting finish late? Pick/pack runs long at DC-2.",
        "Why does pick/pack run long? Frequent re-picks from stale bin locations.",
        "Why are bin locations stale? No standard cycle-count cadence (root cause)."
      ],
      "fishbone": {
        "People": ["Peak-shift understaffing", "Temp picker training gaps"],
        "Process": ["No cycle-count cadence", "Manifest cutoff too close to pickup"],
        "Machine/Technology": ["Handheld scanners drop connection"],
        "Material": ["Mislabeled inbound stock"],
        "Measurement": ["Timestamps not validated until this project"],
        "Environment": ["Dock congestion at peak"]
      },
      "pareto": [
        {"cause": "Late carrier pickup", "count": 210},
        {"cause": "Re-pick from stale bins", "count": 165},
        {"cause": "Scanner downtime", "count": 70},
        {"cause": "Mislabeled inbound", "count": 35},
        {"cause": "Dock congestion", "count": 20}
      ],
      "fmea": [
        {"failure_mode": "Miss carrier cutoff", "effect": "Late delivery", "cause": "Late manifest", "severity": 8, "occurrence": 7, "detection": 6, "action": "Move cutoff 60 min earlier; alert at T-90"},
        {"failure_mode": "Re-pick error", "effect": "Cycle-time spike", "cause": "Stale bin data", "severity": 6, "occurrence": 8, "detection": 7, "action": "Daily cycle counts on A-movers"},
        {"failure_mode": "Scanner dropout", "effect": "Pick delay", "cause": "Wi-Fi dead zones", "severity": 5, "occurrence": 4, "detection": 3, "action": "AP survey; replace units"}
      ]
    },
    {
      "name": "Improve",
      "objective": "Pilot fixes on the vital-few causes.",
      "activities": ["Piloted earlier cutoff and daily cycle counts at DC-2"],
      "findings": ["DC-2 on-time rose 79% -> 94% over 6 weeks"],
      "gate": "Pilot beats baseline with significance.",
      "gate_met": true,
      "tables": [
        {"title": "Pilot results (DC-2)", "headers": ["Metric", "Before", "After", "Target"],
         "rows": [["On-time %", "79%", "94%", "95%"], ["Order-to-ship hrs", "18.5", "11.2", "12"]]}
      ]
    },
    {
      "name": "Control",
      "objective": "Lock in the gains and roll out.",
      "activities": ["Wrote control plan", "Set weekly review", "Scheduled rollout to remaining DCs"],
      "findings": ["Control plan owned by DC leads; SPC chart on on-time %"],
      "gate": "Control plan live; owners assigned.",
      "gate_met": false,
      "control_plan": [
        {"metric": "On-time delivery %", "target": ">= 95%", "method": "SPC chart", "frequency": "Daily", "owner": "DC lead", "reaction": "Root-cause if 2 days < 92%"},
        {"metric": "Cycle-count compliance", "target": "100% A-movers/day", "method": "WMS report", "frequency": "Daily", "owner": "Inventory lead", "reaction": "Escalate misses same day"}
      ]
    }
  ],
  "root_causes": [
    {"cause": "No cycle-count cadence causing stale bins and re-picks", "verified": true, "evidence": "Re-pick rate correlates 0.8 with late hours"},
    {"cause": "Manifest cutoff too close to carrier pickup", "verified": true, "evidence": "Pilot moving cutoff cut misses 60%"}
  ],
  "countermeasures": [
    {"root_cause": "Stale bins", "action": "Daily cycle counts on A-movers", "owner": "Inventory lead", "due": "Q3"},
    {"root_cause": "Tight cutoff", "action": "Move manifest cutoff 60 min earlier", "owner": "DC lead", "due": "Q3"}
  ]
}
```

Notes:
- `method` is `rca` | `dmaic` | `dmadv`; it sets the header and expected phases (you still list the phases explicitly).
- For **RCA**, a lighter spec is fine: often just Define/Explore/Prioritize/Verify/Countermeasure phases with `five_whys`, `fishbone`, `pareto`, plus top-level `root_causes` and `countermeasures`.
- `fmea` items: omit `detection`/`occurrence`/`severity` to leave RPN blank (template); include all three to compute and color RPN.
- `gate_met` false flags a phase as not yet cleared in all outputs.
- `tables` is a generic block for anything method-specific (pilot results, concept scoring, CTQ targets).

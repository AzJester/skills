# Porter Value Chain Reference

The activity definitions, the scoring rubric, the priority-flag logic the script enforces, the diagram layout, and the JSON schema with a complete worked example.

## Contents
1. The value chain (primary and support activities)
2. Scoring the activities
3. Priority-flag logic
4. Margin logic
5. The diagram
6. JSON schema (complete example)

---

## 1. The value chain

Michael Porter's value chain splits everything a business does into activities that create the product or service (primary) and activities that make the primary activities possible (support). The unit of analysis is the activity, not the department; the same department can span more than one activity.

**Primary activities, in order:**
- **Inbound Logistics**: receiving, warehousing, and internal handling of inputs before they enter operations.
- **Operations**: converting inputs into the finished product or service. Usually the largest cost center.
- **Outbound Logistics**: collecting, storing, and physically distributing the output to buyers.
- **Marketing & Sales**: the means by which buyers are made aware of the offer and induced to buy it, including pricing and channel choice.
- **Service**: activities that maintain or enhance the value of the product after the sale (installation, repair, support, training).

**Support activities:**
- **Firm Infrastructure**: general management, finance, legal, planning, quality management. Supports the whole chain, not one activity.
- **Human Resource Management**: recruiting, hiring, training, development, and compensation, across all activities.
- **Technology Development**: know-how, procedures, and technology embedded in every activity, including R&D, process automation, and product design.
- **Procurement**: purchasing inputs used anywhere in the chain (raw materials, services, equipment), not just direct materials.

Use exactly these nine activities. If the business genuinely does not have meaningful content in one (for example, a pure software company may have thin Inbound Logistics), keep the activity in the analysis with a low cost share and a note, rather than dropping it; the comparability of the standard model is part of its value.

---

## 2. Scoring the activities

Each activity in the spec carries:

- **description**: one or two sentences on what the activity actually does in this business. Specific beats generic; name the plants, systems, or teams involved.
- **cost_pct**: the activity's share of total cost, as a number on a 0-100 scale (30 means 30%, not 0.3). Optional, but the priority flags and the margin read are weaker without it. Across all nine activities the shares should sum to roughly 100; the script flags it when they do not.
- **strength**: 1-5, how well the activity is executed relative to competitors. 1 is a clear weakness, 3 is competitive parity, 5 is a genuine source of advantage.
- **differentiation**: 1-5, how much the activity contributes to what makes the offer distinct in the eyes of the customer. 1 means the activity is undifferentiated (a commodity input to the offer), 5 means the activity is a primary reason customers choose this business over another.
- **opportunities**: a short list of concrete moves that would raise strength, raise differentiation, or lower cost for that activity. Keep each entry to one clause; put the reasoning in description instead.

Strength and differentiation are independent axes. An activity can be executed excellently (strength 5) while contributing little to differentiation (a well-run but commodity-like Inbound Logistics), and an activity can be a huge differentiator while being poorly executed (an R&D group with breakthrough ideas but weak delivery discipline). Score them separately; do not let a high score on one pull the other up.

---

## 3. Priority-flag logic

The script flags two kinds of priority activity. Both compare strength against a threshold, then pair it with either cost or differentiation.

**Cost-reduction priority**: `cost_pct` is at or above the mean `cost_pct` across all activities that have a value, AND `strength` is 2 or below.

Rationale: the activity is consuming an above-average share of cost while being weakly executed. That combination compresses margin twice over, once through the raw spend and again through the execution drag (rework, delay, quality cost) that a weak activity typically carries. It is a candidate for consolidation, automation, outsourcing, or renegotiation, not necessarily for cutting outright.

**Differentiation-improvement priority**: `differentiation` is 4 or above AND `strength` is 2 or below.

Rationale: the activity is one of the real reasons customers prefer this business, but it is not being executed well enough to realize that potential. This is upside, not waste: investing here should show up as higher perceived value or willingness to pay, not as lower cost. Treat it differently from a cost-reduction priority in the recommendation you write; do not suggest cutting spend on a strong differentiator that merely needs better execution.

An activity can carry both flags at once (a high-cost, high-differentiation, weakly-executed activity, such as an underfunded R&D group in a technology-driven business). The workbook and memo mark that combination explicitly rather than picking one label.

The strength threshold (2) and the differentiation threshold (4) are fixed constants in the script (`LOW_STRENGTH_MAX`, `HIGH_DIFF_MIN`), matching the 1-5 scale above. The cost threshold is the average `cost_pct` across the activities actually scored, so it adapts to whatever cost structure the business has instead of assuming a fixed percentage.

Color coding used throughout the outputs: green is strong (4-5), amber is moderate (3), red is weak (1-2), gray means not scored.

---

## 4. Margin logic

`value_total` is an optional single number representing what the value chain captures from the market (for example, annual revenue, or a stated perceived value if the analysis is more qualitative). It is not broken down by activity; the `cost_pct` figures are the only per-activity cost signal.

Because of that, margin is read qualitatively, not computed as a hard dollar figure:

- If `value_total` is supplied, the outputs report it plainly, then explain that margin is the relationship between what is captured (`value_total`) and where spending concentrates (the `cost_pct` profile), not a subtraction of two dollar figures.
- The priority flags are the two places margin actually moves: cost-reduction priorities are where margin is being given up to weak execution, and differentiation-improvement priorities are where more margin could be captured if execution caught up with the activity's differentiation potential.
- If `value_total` is omitted, the outputs say so plainly and rely on the cost and strength/differentiation profile alone.

---

## 5. The diagram

The bundled script renders a Porter-style value chain diagram with graphviz:

- The four support activities sit in a labeled row at the top (a graphviz cluster), left to right in the canonical order.
- The five primary activities sit in a left-to-right sequence below, connected by arrows in the standard order (Inbound Logistics, Operations, Outbound Logistics, Marketing & Sales, Service).
- Each primary activity box is colored by its strength score (green/amber/red/gray), so weak links in the chain are visible at a glance.
- A **MARGIN** node sits at the right, after Service, representing the outcome the whole chain is built to produce.

The diagram is generated once per run and embedded in all three deliverables: as a picture in the Word memo (`Inches(6.3)` wide), as a base64-encoded image in the HTML page (fully self-contained, no external file references), and as an image on the Summary sheet of the Excel workbook. If graphviz or the `dot` binary is not available, the script skips the diagram and still produces all three files; the HTML and memo note that the diagram is unavailable instead of failing.

---

## 6. JSON schema

```json
{
  "meta": {
    "company": "string, required in practice though not enforced",
    "title": "string",
    "author": "string",
    "date": "string, any format you use consistently"
  },
  "value_total": 0,
  "primary": [
    {
      "name": "Inbound Logistics",
      "description": "string",
      "cost_pct": 0,
      "strength": 1,
      "differentiation": 1,
      "opportunities": ["string", "string"]
    }
  ],
  "support": [
    {
      "name": "Firm Infrastructure",
      "description": "string",
      "cost_pct": 0,
      "strength": 1,
      "differentiation": 1,
      "opportunities": ["string", "string"]
    }
  ]
}
```

Notes:
- `primary` should carry all five canonical names (Inbound Logistics, Operations, Outbound Logistics, Marketing & Sales, Service) and `support` all four (Firm Infrastructure, Human Resource Management, Technology Development, Procurement). The script matches activities to the canonical list by name (case-insensitive, punctuation-insensitive), fills in any missing activity as a blank row rather than crashing, and keeps anything extra you supply under a different name.
- `cost_pct` is on a 0-100 scale and is optional per activity; omit it (or leave the whole spec blank) for a template run. The script handles missing cost, strength, differentiation, or opportunities everywhere without failing; it simply leaves those cells blank and skips any priority flag that needs the missing number.
- `strength` and `differentiation` are integers 1-5.
- `opportunities` is a list of short strings; it can be empty.
- `value_total` is optional; omit it if there is no reliable figure to anchor the margin narrative to.

### Complete worked example

A mid-size manufacturer with all nine activities populated, cost shares summing to 100, and three activities crossing the priority thresholds (one cost-reduction priority, two differentiation-improvement priorities).

```json
{
  "meta": {
    "company": "Atlas Component Manufacturing, Inc.",
    "title": "Atlas Component Manufacturing Value Chain Analysis",
    "author": "Operations Strategy Team",
    "date": "2026-07-07"
  },
  "value_total": 185000000,
  "primary": [
    {
      "name": "Inbound Logistics",
      "description": "Receiving, warehousing, and internal transfer of steel coil, fasteners, and purchased components from roughly 40 suppliers into the Ohio and Texas plants.",
      "cost_pct": 9,
      "strength": 3,
      "differentiation": 2,
      "opportunities": [
        "Consolidate raw material suppliers to cut freight cost",
        "Add vendor managed inventory for the top three steel suppliers"
      ]
    },
    {
      "name": "Operations",
      "description": "CNC machining, stamping, welding, and assembly across both plants. The largest cost center and the core of the physical product.",
      "cost_pct": 32,
      "strength": 4,
      "differentiation": 3,
      "opportunities": [
        "Add a second CNC line to cut changeover time",
        "Pilot predictive maintenance on the stamping press"
      ]
    },
    {
      "name": "Outbound Logistics",
      "description": "Order consolidation, packaging, and LTL and FTL shipment of finished brackets and assemblies to distributors and OEM customers.",
      "cost_pct": 14,
      "strength": 2,
      "differentiation": 2,
      "opportunities": [
        "Renegotiate LTL carrier contracts",
        "Regionalize the finished goods warehouse network to cut last mile cost"
      ]
    },
    {
      "name": "Marketing & Sales",
      "description": "Direct sales team, distributor management, trade shows, and a technical spec sheet library. Limited digital presence today.",
      "cost_pct": 10,
      "strength": 2,
      "differentiation": 4,
      "opportunities": [
        "Build a technical specification content hub for engineers",
        "Add a product configurator to the website"
      ]
    },
    {
      "name": "Service",
      "description": "Warranty handling, field technical support, and spare parts fulfillment for OEM accounts.",
      "cost_pct": 6,
      "strength": 3,
      "differentiation": 4,
      "opportunities": [
        "Launch a proactive maintenance reminder program",
        "Publish real time spare parts availability for top accounts"
      ]
    }
  ],
  "support": [
    {
      "name": "Firm Infrastructure",
      "description": "Finance, legal, and the two instance ERP environment that supports planning, quoting, and the monthly close.",
      "cost_pct": 8,
      "strength": 3,
      "differentiation": 2,
      "opportunities": [
        "Consolidate the two ERP instances onto one",
        "Automate the monthly close checklist"
      ]
    },
    {
      "name": "Human Resource Management",
      "description": "Recruiting, training, and safety programs for a workforce of roughly 650 machinists, welders, and assemblers.",
      "cost_pct": 5,
      "strength": 3,
      "differentiation": 2,
      "opportunities": [
        "Build a machinist apprenticeship pipeline",
        "Introduce a skills based pay ladder"
      ]
    },
    {
      "name": "Technology Development",
      "description": "Product engineering, the materials lab, and a small R&D group working on alloy and forming process improvements.",
      "cost_pct": 10,
      "strength": 2,
      "differentiation": 5,
      "opportunities": [
        "Fund an R&D program for a lighter weight alloy bracket",
        "File a patent on the new forming process"
      ]
    },
    {
      "name": "Procurement",
      "description": "Sourcing and contracting for steel, fasteners, coatings, and outside services across both plants.",
      "cost_pct": 6,
      "strength": 4,
      "differentiation": 2,
      "opportunities": [
        "Extend the supplier scorecard to include sustainability metrics",
        "Move remaining spot buys to indexed contracts"
      ]
    }
  ]
}
```

With this input, cost shares sum to 100, the mean cost share is 11.1%, and the priority flags come out as:
- **Cost-reduction priority**: Outbound Logistics (14.0% cost share, above the 11.1% average, strength 2).
- **Differentiation-improvement priority**: Marketing & Sales (differentiation 4, strength 2) and Technology Development (differentiation 5, strength 2).

### Template (blank) case

For a starting-point template, supply the nine activity names with everything else blank or omitted:

```json
{
  "meta": {"company": "New Analysis", "title": "", "author": "", "date": ""},
  "primary": [
    {"name": "Inbound Logistics"},
    {"name": "Operations"},
    {"name": "Outbound Logistics"},
    {"name": "Marketing & Sales"},
    {"name": "Service"}
  ],
  "support": [
    {"name": "Firm Infrastructure"},
    {"name": "Human Resource Management"},
    {"name": "Technology Development"},
    {"name": "Procurement"}
  ]
}
```

The script fills every missing field with a blank, skips the cost-sum check and both priority flags (there is nothing to compare), and still produces all four output files so the template can be handed to someone to fill in.

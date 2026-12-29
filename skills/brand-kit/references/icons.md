# Icons

120 line icons from Lucide v0.460.0 (ISC license, free for commercial use; keep `assets/icons/LICENSE-lucide.txt` with any exported set). Base files in `assets/icons/` use `currentColor`; never ship them unstyled.

## The set

**AI and data:** AI (`brain-circuit`), Compute (`cpu`), Autonomy (`bot`), Generative AI (`sparkles`), Data (`database`), Servers (`server`), Cloud (`cloud`), Code (`binary`)

**Sensing and EW:** Sensing (`radar`), EW and comms (`radio-tower`), Antennas (`antenna`), Ground station (`satellite-dish`), Space (`satellite`), Signals (`audio-waveform`), ISR (`scan-eye`), Observation (`binoculars`)

**Signals and networks:** Wi-Fi (`wifi`), Signal strength (`signal`), Routers (`router`), Cabling (`cable`), Radio (`radio`), Power (`zap`), Ports (`ethernet-port`), Network graph (`chart-network`)

**Mission and command:** Targeting (`crosshair`), Objectives (`target`), Mission plan (`waypoints`), Routes (`route`), Maps (`map`), Navigation (`compass`), Layers (`layers`), Networks (`network`)

**Domains and logistics:** Air (`plane`), Maritime (`ship`), Launch (`rocket`), Ground (`truck`), Terrain (`mountain`), Global (`globe`), Supply (`package`), Depot (`warehouse`)

**Security and cyber:** Assurance (`shield-check`), Threats (`shield-alert`), Security (`lock`), Access (`key-round`), Identity (`fingerprint`), Exploits (`bug`), Systems (`server-cog`), Clearances (`user-check`)

**Test and engineering:** Test (`flask-conical`), Evaluation (`clipboard-check`), Metrics (`gauge`), Telemetry (`activity`), Measurement (`ruler`), Maintenance (`wrench`), Research (`microscope`), Timing (`timer`)

**Capture and contracts:** Proposals (`file-text`), Contracts (`signature`), Business (`briefcase`), Compliance (`scale`), Partners (`handshake`), Awards (`award`), Wins (`trophy`), Certified (`badge-check`)

**Government and acquisition:** Government (`landmark`), Agency (`building-2`), Approval (`stamp`), Submitted (`file-check`), Protests (`gavel`), Funding (`circle-dollar-sign`), Pricing (`receipt`), Policy (`scroll-text`)

**Analytics:** Trends (`chart-line`), Comparison (`chart-column`), Share (`chart-pie`), Growth (`trending-up`), Correlation (`chart-scatter`), Tables (`table`), Statistics (`sigma`), Cost (`calculator`)

**Status:** Complete (`circle-check`), Warning (`triangle-alert`), Critical (`octagon-alert`), Failed (`circle-x`), Note (`info`), On hold (`circle-pause`), Late (`clock-alert`), Not started (`circle-dashed`)

**People and training:** Teams (`users`), Training (`graduation-cap`), Briefings (`presentation`), Reading (`book-open`), Speaking (`mic`), Video (`video`), Discussion (`message-square`), Ideas (`lightbulb`)

**Research and media:** Library (`library`), Articles (`newspaper`), Quotes (`quote`), Writing (`pen-line`), Notes (`notebook-pen`), Play (`play`), Production (`clapperboard`), Podcast (`podcast`)

**Planning and delivery:** Schedule (`calendar-check`), Deadlines (`clock`), Lead time (`hourglass`), Milestones (`milestone`), Goals (`flag`), Tasks (`list-checks`), Workflow (`kanban`), Iteration (`repeat`)

**Web and navigation:** Next (`arrow-right`), External link (`external-link`), Download (`download`), Link (`link`), Search (`search`), Menu (`menu`), Email (`mail`), Share (`share-2`)

## Style per palette

- **Candidate systems:** the Icons section of each option file sets stroke weight, end style, line color and tile treatment.
- **Approved palettes and S&L Milestone:** 1.5 stroke, round ends, primary color. Tiles are primary circles with white icons.

## Rules

- One icon style per piece. Never mix line and filled icons.
- Line color carries the icon. Use the accent for one active or highlighted icon only.
- Sizes: 20 to 32 px in documents, 28 to 48 px on slides and web. In tiles the icon is half the tile width.
- Label icons in diagrams and feature rows; an icon alone never carries meaning.
- Status: the Status group gives each state its own shape (circle check, triangle, octagon, circle x). Always add the word as well, and never show status as a colored dot alone. That keeps status readable for colorblind readers and in black-and-white print.
- The ST badge is not an icon. Never restyle it to match the set.

## Export

```bash
python3 scripts/export_icons.py --palette A3 --style line --out ./icons-a3          # styled SVGs, all 80
python3 scripts/export_icons.py --palette A3 --style tile --size 112 --png --out ./tiles-a3
python3 scripts/export_icons.py --palette deep-harbor --icons radar,cpu,shield-check --out ./icons-dh
```

`--png` needs `cairosvg` (`pip install cairosvg`); without it the script writes SVG only. PowerPoint and Word accept the SVGs directly and keep them sharp.

## Adding icons

Any Lucide icon (lucide.dev) works with the same style rules. Add its SVG from the `lucide-static` npm package to `assets/icons/` and reference it by name.

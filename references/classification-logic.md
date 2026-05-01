# Classification Logic

How to translate raw findings into 🟢/🟡/🔴 classifications and a top-line verdict.

---

## Per-check thresholds

### Check 1 — Stage-to-stage conversion trends

- 🟢 Healthy: All stage conversion rates stable or improving YoY
- 🟡 Watch: One stage with conversion drop of 5–10 points YoY at flat-or-up volume
- 🔴 Leak: One or more stages with conversion drop >10 points YoY at flat-or-up volume

### Check 2 — Time-in-stage trends

- 🟢 Healthy: Median days-in-stage stable or improving across all stages
- 🟡 Watch: One stage with median days +20–40% YoY
- 🔴 Leak: One stage with median days +40% YoY OR multiple stages with +20% YoY

### Check 3 — Stalled pipeline

- 🟢 Healthy: <15% of open pipeline stalled
- 🟡 Watch: 15–30% stalled, OR any single rep >40% stalled
- 🔴 Leak: >30% of open pipeline stalled

### Check 4 — Closed-Lost reasons

- 🟢 Healthy: No single reason >30% of losses, distribution matches expected pattern
- 🟡 Watch: One reason 30–50% of losses, OR significant rep-level concentration
- 🔴 Leak: One reason >50% of losses, OR clear pattern (e.g., "no decision" dominates suggesting weak discovery)

### Check 5 — Win rate by source

- 🟢 Healthy: Source-level win rates stable, blended rate stable
- 🟡 Watch: Blended rate dropped 5–10 points but source-level rates stable (mix shift problem)
- 🔴 Leak: Multiple sources showing win rate decline >10 points YoY

### Check 6 — Win rate by ICP fit

- 🟢 Healthy: Pipeline mix roughly matches win mix
- 🟡 Watch: 50–70% of wins concentrated in one segment that's <50% of pipeline
- 🔴 Leak: >70% of wins in one segment that's <50% of pipeline (clear targeting mismatch)

### Check 7 — SDR-to-AE handoff

- 🟢 Healthy: Held rate >75%, held-to-opp rate stable YoY
- 🟡 Watch: Held rate 60–75%, OR held-to-opp dropped 5–15 points YoY
- 🔴 Leak: Held rate <60%, OR held-to-opp dropped >15 points YoY

### Check 8 — Pipeline coverage by stage

- 🟢 Healthy: Each stage shows coverage appropriate to its conversion rate (typically 3x+ early, declining toward close)
- 🟡 Watch: One mid-funnel stage <2x while later stages healthy
- 🔴 Leak: Multiple stages <2x, OR proposal/negotiation <1x while quota unmet

---

## Top-line verdict logic

After classifying all eight checks, classify the org as:

### Acquisition Problem

- All conversion-related checks (1, 2, 3, 7, 8) are 🟢 or mostly 🟢
- Top-of-funnel volume (looked at separately — lead/MQL/contact creation trends) is flat or down
- The "double the leads" gut-check answer is YES, you'd hit your number

**Verdict language:** "The funnel is converting at healthy rates; the constraint is volume entering it. Spend on acquisition is justified."

### Conversion Problem

- 2+ red findings or 4+ yellow/red findings concentrated in checks 1, 2, 3, 4, 7, 8
- Top-of-funnel volume is flat or up
- The "double the leads" gut-check answer is NO, more leads just means more leakage

**Verdict language:** "The funnel is leaking. Adding acquisition spend will not improve outcomes. Fix the leak first."

### Targeting / Mix Problem

- Checks 5 and/or 6 are 🔴 while most other checks are 🟢/🟡
- Win rates by source or ICP segment are healthy but the mix has shifted

**Verdict language:** "Lead volume is fine and conversion is fine within the right segments. The org is generating or routing leads outside the high-converting profile."

### Mixed

- Findings span both acquisition and conversion red flags
- Common in fast-growing orgs where multiple problems compound

**Verdict language:** "Multiple weaknesses present. Sequence the fixes — address conversion leaks first because acquisition spend amplifies whatever happens downstream."

### Insufficient Data

- 4+ checks marked ⚪ Insufficient data

**Verdict language:** "Data hygiene gaps prevent a full diagnosis. The instrumentation work to enable this diagnosis is itself the highest-leverage RevOps project right now."

---

## Severity ranking for "Top 3 Leaks"

When ranking the top 3 issues for the executive summary:

1. Sort all 🔴 findings by impact:
   - Stage conversion drops >15 points = highest
   - Stalled pipeline >40% = high
   - Lost-reason concentration >50% = high
   - All others 🔴 = standard high
2. If fewer than 3 reds, fill with 🟡 findings sorted same way
3. For each, write:
   - **What's happening** (one sentence with the number)
   - **Why it matters** (one sentence connecting to revenue impact)
   - **Recommended next step** (one specific action — not "improve discovery" but "audit last 20 closed-lost-no-decision deals to identify pattern")

---

## 30/60/90 action plan defaults

The action plan section should be tailored to findings, but defaults by verdict:

**Conversion Problem default sequence:**
- Days 1–30: Deep dive on the worst-performing stage. Listen to 10 calls. Identify the specific failure mode.
- Days 31–60: Implement a process change at that stage (qualification framework, mutual action plan, exit criteria, etc.). Train reps.
- Days 61–90: Measure conversion rate change at that stage. Iterate.

**Acquisition Problem default sequence:**
- Days 1–30: Audit current source mix and CAC by source. Identify highest-converting source with capacity to scale.
- Days 31–60: Increase investment in that source. Maintain conversion-rate vigilance to ensure scale doesn't degrade quality.
- Days 61–90: Measure pipeline coverage and projected hit rate.

**Targeting / Mix Problem default sequence:**
- Days 1–30: Document current ICP definition. Compare to actual win profile. Update.
- Days 31–60: Update lead scoring, routing rules, and SDR target lists to match. Suppress or deprioritize off-ICP leads.
- Days 61–90: Measure win rate trend. Should improve as mix shifts back toward ICP.

Always frame these as defaults to be customized — the report should say "based on the findings above, here's a starting sequence" rather than "do these things."

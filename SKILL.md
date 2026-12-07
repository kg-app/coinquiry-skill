---
name: coinquiry-narrative-page
description: Turn a dataset into a standalone, NYT-style scrolling story page that answers a small, user-approved set of targeted questions (max 4 main, 1-3 follow-ons each, 8 total). Use for CoInquiry data inquiry pages.
---

# CoInquiry narrative page

Version v5.0.0r (released, Dec 2026). Includes the Challenge beat, collapsible questions, margin trail, grade pop-over, a steadier Pinned chart and the wider About panel.

Produces ONE self-contained HTML file: hero, data summary, then each question as a scrolling story
with charts that animate into view. The page is fixed (no live agent, no creating questions after
generation) so the user can download and publish it anywhere. The agent analyses; the Python
scripts validate and render; the browser only displays.

## Workflow

1. **Ingest and profile.** Load the file, record row counts and per-column completeness
   (`scripts/stats_helpers.py: completeness`). Look for data problems by eye as well as by script:
   unit errors, sentinel values (-1, 999), spelling variants, duplicates, case differences. Profilers
   miss semantic issues such as a currency or unit change in one source. Clean into a new file and
   keep a cleaning log (what, how many rows, found by script or by review). Never edit the original.
2. **Propose questions IN CHAT, not on the page.** After profiling, list 4-8 candidate questions as a
   checklist, ALL CHECKED by default, grouped as main questions with their follow-ons. Show each
   one's columns and grade. The user can uncheck, reword or add their own. Enforce the caps:
   - at most 4 main questions, 1-3 follow-ons under each main, 8 questions in total, 2 levels only;
   - a follow-on refines its parent (a different cut, a stricter measure, a confounder check).
   Use a plain-text checklist (AskUserQuestion allows only 4 options). If the user is absent,
   keep all questions, state that you did, and continue.
3. **Grade each question on its own columns.** Grade = least complete column in its scope
   (A >= 95%, B >= 85%, C >= 70%, D below). The whole-file grade can be D while questions are A-C.
   A C or D question needs the user's approval in chat; set `approved: true` only after they say so.
4. **Analyse every question up front** with the 8 authored beats below. Compute everything in code;
   never write a number you did not compute. Use Wilson intervals for rates
   (`wilson()`), report n beside every rate, and compare within strata before claiming an effect.
5. **Write `story.spec.json`** (format in `references/spec.md`). Questions go in reading order.
6. **Validate and render.**
   `python3 scripts/validate_spec.py story.spec.json` then
   `python3 scripts/render_story.py story.spec.json story.html [--hero image.jpg]`.
   Fix every ERROR. Read each warning and decide.
7. **Look at it.** Open the page in a browser (Playwright is fine), screenshot the hero, the data
   summary, one question and a follow-on in Scroll and Pinned modes (desktop and a 390px phone width),
   and check the console for errors. Use `scrollTo` with `behavior:'auto'` in tests; the page smooth-scrolls. Then deliver the file.
   Say what was and was not verified.

## The 8 authored beats (the 9th is generated)

Every question has exactly these, in this order. The page adds a 9th (Follow-ups, or Open threads
when there are no follow-ons) from the `open` list.

| # | Facet | What to write |
|---|-------|---------------|
| 1 | Answer | Lead with the finding in one sentence of the headline, numbers in the text. |
| 2 | Evidence | The comparison that supports it; split by the confounder that matters. |
| 3 | Context | Who is in the data, scale, base rates, external facts marked `external: verify`. |
| 4 | Anomalies & outliers | Cells or records that break the pattern; real extremes; say if each is an error. |
| 5 | Uncertainty & data issues | Intervals, small n, missingness (and whether it is random), repairs made. |
| 6 | Counterfactual | Conditional arithmetic only ("at the other group's rate, N more"). Mark the chart hatched. State that it is not a causal claim. |
| 7 | Challenge | The Reflection practice. A `notes` visual with 2-4 items: the strongest objection, what the answer rests on, and what evidence would overturn it. Challenge the answer using only what the file can or cannot show; do not invent new data. |
| 8 | What this changes | Three numbers to carry forward (`take` visual). |

Rules that keep the page honest: no causal language; no number that is not computed; intervals or
n on every rate; a follow-on must not repeat its parent's counterfactual; external facts are chipped
`x` (dashed) and worded "verify"; data repairs are chipped `d`; signals `s`.

## Hard limits and design decisions (do not relax without asking)

- Targeted inquiry, not a dashboard: no free exploration, no live question creation on the page.
- Questions are chosen in chat before generation. The page contains no "edit questions" control.
- The headline is neutral and about the dataset, so it does not depend on which questions were chosen.
- Every question can collapse to its head block (kicker, question, short answer, scope tag, grade). Main questions start open, follow-ons start collapsed, and a collapsed main question hides its follow-ons, so "Collapse all" leaves only the primary questions. Jump links and the trail expand whatever they need. Full story mode expands everything.
- Grades below A are drawn in the attention colour (B outlined, C and D solid) in the head tag, the sticky bar and the margin trail. The sticky bar's grade button opens a pop-over that lists each scope column's completeness, names the weakest column and states the approval note.
- A compact "Where you are" trail sits in the left margin at viewport widths of 1440px and up (hidden below that; the Trail panel covers narrower screens). Scroll progress is a thin horizontal strip on the sticky section bar, not a vertical rail.
- The About panel is a wide two-column dialog (framework diagram left, description, "Why it exists", principles, credit and link right). The hero carries a small framework tile that opens it.
- Three reading modes, switched in the header (the page always opens in Scroll story):
  **Scroll story** (text left, each chart animates in beside its text), **Pinned chart** (the chart stage
  stays centred with CSS sticky while the beat text scrolls past; the chart box is fixed in size and position and only crossfades between beats, with no redraw or slide;
  on narrow screens the stage pins to the top), and **Full story** (static, everything expanded, no motion).
  Pinned positioning must stay CSS sticky. Moving the stage from scroll handlers makes it vibrate on phones.
- Style comes from the framework tokens in `assets/template.html` (paper, ink, steel blue, rust;
  IBM Plex Sans and Mono). Do not restyle per project. Hero image is optional and kept at 5% opacity.

## Files

- `scripts/validate_spec.py` contract checks (caps, beat order, chart fields, grades, approval).
- `scripts/render_story.py` embeds the spec, logo, framework diagram and optional hero image.
- `scripts/stats_helpers.py` wilson, grade, completeness, standardise.
- `assets/template.html` the whole page (CSS and JS, three reading modes); `assets/logo.svg`, `assets/framework.svg`.
- `references/spec.md` spec format and chart parameter reference.
- `examples/titanic.spec.json` a full working example (8 questions on the Titanic passenger file).

## Delivering

Send the HTML with SendUserFile (or publish it as an artifact when the user wants a link). Mention
the grade caveats, any approved C/D questions, any external facts marked "verify", and whether you
opened the page. Offer to change the hero image or the question set.

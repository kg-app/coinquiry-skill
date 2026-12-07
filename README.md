# CoInquiry Narrative Tool (v5.0.0r)

A Claude skill that turns a dataset into a standalone, scrolling data-story page. The page answers a small set of pre-approved questions (up to 4 main questions, 1–3 follow-ons each, 8 in total). Each question gets a data-quality grade from A to D.

Part of the CoInquiry framework, a purpose-centered approach to collaborative human–agent inquiry. Created by Sid Thakur, Ph.D.

## How it works
1. Claude profiles your data and proposes questions in chat. You uncheck, reword or add questions.
2. Claude analyses every question and writes a spec file.
3. Python scripts validate the spec and render **one self-contained HTML page**. No server or agent is needed to view it.

Each question follows 8 beats (Answer, Evidence, Context, Anomalies, Uncertainty, Counterfactual, Challenge, What this changes), followed by follow-ups or open threads. The page has three reading modes: Scroll story, Pinned chart, and Full story.

## Install
- **Claude app:** upload `coinquiry-narrative-page-v5.0.0r.skill` in Settings, in the skills section.
- **Claude Code:** `unzip coinquiry-narrative-page-v5.0.0r.skill -d ~/.claude/skills/`

## Use
Ask Claude to build a CoInquiry story from your CSV or Excel file.

To render by hand:

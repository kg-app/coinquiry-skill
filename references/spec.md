# story.spec.json reference

Top level: `meta`, `stats`, `summary`, `questions`, optional `hero_image` (path), optional `about`.

## meta
`kicker` (small caps line), `title` (neutral, dataset-based), `lede` (one sentence on the file; the page
appends "N questions, all analysed before this page was assembled."), `dataset` (file name),
`author`, `year`, `footer_note`, `page_file` (name used by the Download button).

## stats
Hero tiles `[{v, l}]`. The page adds "questions" and "dataset grade -> question grades" tiles itself.

## summary (the data section before Q1)
- `headline`, `lead`
- `frame`: `note` (caption), `grain`, `columns` [str], `rows` [[...]] (use `null` for a missing value,
  shown as "missing"), optional `cols` (CSS grid-template-columns; default suits 8 columns with the
  name in column 4)
- `split`: `{pct, yes, no}` outcome bar
- `minis`: up to 3 cards `{title, sub, rows:[{l, v, hot?}]}`; `hist`: `{title, sub, bins:[{l,v}], note}`
- `quality`: `grade` (whole file), `blurb`, `columns:[{n, p}]` (percent complete; drives all question grades),
  `checks:[{label, complete, valid, unique, fresh, grade}]` (original vs cleaned)
- `cleaning`: `rows:[{a, n, t, semantic?}]` (`semantic: true` = found by review, not the profiler), `found_by`
- `gaps`, `demo_note` (optional)

## questions[]
`id` ("Q1", "Q1.1"; any unique string), `parent` (null or a main id), `text`, `scope` [columns],
`grade` (must equal the grade computed from `scope`), `approved` (true required for C/D), `answer`
(one-sentence short answer), `beats` (exactly 8), `open` [str] (threads when there are no follow-ons).

Beat: `{facet, head, text, chips:[{t, kind}], visual}`. Facets in order: Answer, Evidence, Context,
Anomalies & outliers, Uncertainty & data issues, Counterfactual, Challenge, What this changes.
Chip kinds: `n` neutral, `s` signal (rust outline), `d` data issue (rust fill), `x` external (dashed).

### visual
- `{kind:"take", tiles:[{v, l}, x3]}` for beat 8 (What this changes).
- `{kind:"notes", title:"THE CHALLENGE", items:[str, ...]}` for beat 7 (Challenge): 2-4 items, for example "Objection: ...", "Rests on: ...", "Would overturn it: ...". Chip it `{t:"Reflection · from the framework", kind:"x"}`.
- `{kind:"chart", type, title, caption, o:{...}}`. Charts are 620x240; labels are drawn for you.
  Bar-type values may carry `vl` (label text), `hot` (rust), `c` ("mid" | "sec" | "ink"), `hatch` (hypothetical).
  `annos:[{t, x, y}]` adds callout labels at pixel positions inside the chart.

| type | o fields |
|------|----------|
| hbars | `items:[{l,v,vl?,hot?,c?,hatch?}]`, `max`, `ticks`, `min?`, `L?` (label gutter), `ref?:{v,t}` dashed reference line |
| vbars | `items:[...]`, `max`, `ticks`, `unit?` |
| pairs | `rows:[{l,a,b,hotA?,hotB?}]`, `la`, `lb`, `max`, `ticks`, `unit?` (two bars per row) |
| range | `items:[{l, k, n}]` (Wilson computed) or `{l, p, ci:[lo,hi], n?}`; `min`, `max`, `showCI?` false to show dots only |
| lines | `xl:[labels]`, `series:[{name, v:[...], c?, hot?, dash?, dy?}]`, `min`, `max`, `ticks` |
| box | `items:[{l, q:[min,q1,median,q3,max], marks?:[{v,t,left?}]}]`, `min`, `max`, `ticks`, `sqrt?`, `pre?` |

Pick the chart from the question: comparison -> hbars/pairs; change across ordered groups -> lines;
distribution -> box; uncertainty -> range; counterfactual -> vbars with a `hatch` bar.

## Grades
`quality.columns[].p` is percent non-missing. A question's grade is the least complete column in `scope`.
A >= 95, B >= 85, C >= 70, D below. The validator recomputes and rejects a mismatch.

## Reading modes (no spec fields needed)
Every spec renders in Scroll story, Pinned chart and Full story. In Pinned chart each question's 9 beats
become 9 screens of text; keep beat text to about 60-90 words so a screen of scrolling is not mostly empty.

## about (optional override)
`{subtitle, description, why, principles:[[name, meaning]], attribution, links:[[label, url]]}`. Defaults describe the CoInquiry framework, include the "Why it exists" paragraph and the author credit and link. Set `about.why` to "" to omit that paragraph.

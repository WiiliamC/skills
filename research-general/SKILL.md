---
name: research-general
description: Research a topic or verify claims with sources. Use specialist workflows for competitor studies or explicitly requested technical surveys.
---

# Research General

Conduct broad, traceable research across heterogeneous sources, then turn the evidence into a clear synthesis. Favor recall during discovery and precision during reporting. Adapt the structure to the question instead of forcing every topic into a comparison report.

## Choose the depth

For a narrow fact check, verify the specific claim, date and scope in a direct source. Cross-check disputed or consequential claims independently. Stop when the question is answered and material uncertainty is clear.

For a broad survey, follow [coverage and evidence guidance](references/broad-research.md). Track important claims and counterevidence, resolve conflicting definitions and stop at diminishing returns. If a source is inaccessible, pursue alternatives and report remaining gaps.

## Source and reliability rules

Prefer sources in this order when they directly address the claim:

1. **Primary records:** laws, regulations, court or government records, official statistics, original datasets, filings, transcripts, speeches, contemporaneous documents, direct announcements, and original research.
2. **Authoritative syntheses:** government or institutional reviews, standards bodies, reputable reference works, systematic reviews, and transparent expert reports.
3. **Credible secondary reporting and analysis:** established newsrooms, specialist publications, and named experts whose methods and sourcing are visible.
4. **Discovery or perspective sources:** aggregators, social media, forums, anonymous posts, and unsourced summaries.

Match source type to claim. Official sources are strongest for what an institution says or records, but independent sources may be necessary for impact, criticism, or verification. First-person accounts can establish a person's stated experience, not prevalence. Search-result snippets and AI summaries are leads, not evidence.

- Verify volatile facts as of an exact date. Distinguish event date, effective date, announcement date, and publication date.
- Cite every nontrivial factual claim, especially numbers, dates, rankings, causal claims, legal or policy status, and claims about named people or organizations.
- Use `unknown`, `uncertain`, `not found`, or `conflicting evidence` when warranted. Explain the search boundary for important missing facts.
- Qualify estimates with owner, population, geography, period, definition, and method. Keep differently defined figures separate.
- Treat source silence as absence of evidence unless the source is demonstrably complete for that field.
- Label allegations, opinions, forecasts, and institutional claims; do not rewrite them as established fact.
- Prefer paraphrase. Quote only when the exact wording matters, and preserve context.

## Output design

Use the user's requested format and language. For substantial research, include the following when relevant:

- Executive answer with major findings, confidence, and the most important caveats.
- Scope and method, including research date, query families, source types, and inclusion or exclusion rules.
- A topic map, taxonomy, timeline, stakeholder map, or comparison table when it materially clarifies the evidence.
- Thematic findings with citations next to claims.
- A source-backed table for multiple entities, events, claims, or options; use `unknown` for material missing fields.
- Conflicts, limitations, negative evidence, and open questions.
- Clearly labeled implications or inference after the evidence.
- A compact source index grouped by role or source type when the report is long.

Do not manufacture a fixed report shape for a narrow request. A fact-check may use claim-by-claim verdicts; a historical investigation may center a timeline; an entity brief may center actors and relationships; a broad topic review may use themes and a source inventory.

## Boundary with neighboring skills

- Use **research-competitor** when commercial competitors, products, vendors, market size or share, pricing, channels, customer segments, business models, or strategic opportunities are central.
- Use **research-tech** when the user explicitly invokes it for a rigorous survey of academic papers, open-source projects, software tools, technical methods, benchmarks, libraries, datasets, or a technical ecosystem.
- Use this skill for the surrounding general context or for mixed-domain research whose core is neither commercial competition nor a systematic technical survey. If a task spans boundaries, apply the specialist skill to its specialist section and this workflow to the remainder without duplicating searches.

## Quality gates

Before completion, verify:

- The answer addresses the user's actual questions, not merely the easiest available sources.
- Important synonyms, languages, time periods, stakeholders, and counterevidence were searched where relevant.
- Major claims trace to direct sources and repeated reports are not counted as independent confirmation.
- Citations support the exact adjacent claims and no search-results pages are cited.
- Conflicting definitions, numbers, dates, and accounts remain visible and explained.
- Facts, source claims, analysis, and inference are distinguishable.
- Material gaps say `unknown` or explain why evidence was not found.
- The final structure is readable; extensive lower-priority evidence is retained in appendices rather than overwhelming the main answer.

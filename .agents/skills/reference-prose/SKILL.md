---
name: reference-prose
description: >-
  Revise LLM-generated or draft technical prose, documentation, and code
  comments into neutral, textbook/encyclopedic reference style. Use when asked
  to clean up AI-sounding writing, scrub stylistic quirks or process leakage
  from docs or comment blocks, or standardize prose for clarity and durability.
---

# Reference Prose

Standardize technical writing and code comments into a neutral, durable
reference register (like a clear textbook, specification, or well-edited
Wikipedia article). The goal is plain, accurate, low-friction prose rather
than a casual or chatty persona.

## Target Register

- **Declarative and mechanism-first:** State what a thing is, how it behaves,
  and under what conditions, without dramatic framing or rhetorical buildup.
- **Explicit syntax:** Prefer grammatical clarity over telegraphic compression.
  Keep optional relative pronouns (`that`, `which`) and repeat nouns when
  omitting them would cause a parse stumble.
- **Proportionate density:** Match sentence length to the idea. Avoid both
  choppy micro-sentences and overloaded clauses packed with qualifiers.
- **Durable framing:** Describe the subject or code as it currently exists,
  free of session, diff, or process artifacts.

## Workflow

1. **Identify the context and load the relevant reference:**
   - For documentation, articles, explanations, or READMEs: read
     [references/prose-quirks.md](./references/prose-quirks.md).
   - For source-code comments and docstrings: read
     [references/code-comments.md](./references/code-comments.md) and
     [references/prose-quirks.md](./references/prose-quirks.md).
   - When revising code comments, read enough surrounding code to tell whether
     a comment duplicates self-documenting code, narrates a past diff, or
     encodes a real invariant.

2. **Audit before editing:**
   - Flag concrete defects by category (rhetorical inflation, punchy-explainer
     tics, syntactic ambiguity, structural misplacement, or process leakage).
   - Distinguish cumulative or clarity-harming quirks from benign, isolated
     word choices. Do not mechanically ban words or punctuation marks when a
     sentence is already clear and accurate.
   - Check for **structural** problems (such as a misplaced rhetorical question
     or a belated definition) that call for moving or deleting text rather than
     rephrasing it in place.

3. **Rewrite for substance and neutral cadence:**
   - Preserve all factual, mathematical, and behavioral accuracy. If removing a
     rhetorical flourish exposes an overstatement (for example, a claim that
     something always happens when it only usually happens), state the accurate
     condition.
   - Replace negative or roundabout phrasing with direct positive conditions
     where clearer.
   - For code comments, delete text that carries no durable value; compress
     what remains to the contract, precondition, or non-obvious rationale.

4. **Self-check against overcorrection:**
   - **No Tier 1 → Tier 2 oscillation:** Stripping corporate buzzwords often
     pushes models into "punchy explainer" habits (staccato fragments,
     imperative roleplay, colon punchlines, antithesis). Verify that the
     rewrite did not introduce these.
   - **No information loss:** Confirm that every real constraint, edge case,
     unit, or caveat from the source is retained (or deliberately moved or
     deleted with reason).
   - **Read aloud for garden-path parses:** Check adjacent noun phrases for
     missing `that`/`which` relativizers and dense noun stacks.

## Extending for House or Workplace Rules

Keep this skill as the domain-neutral core. A project- or workplace-specific
skill (for example, an internal code-comment reviewer) can load
[references/code-comments.md](./references/code-comments.md) and layer local
conventions—such as issue-tracker URL formats, docstring tags, or team
terminology—on top without repeating the base prose taxonomy.

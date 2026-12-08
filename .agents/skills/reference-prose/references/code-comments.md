# Code Comment & Docstring Revision Guide

Reusable guidelines for revising source-code comments and docstrings into
concise, durable reference documentation. Apply these alongside
[prose-quirks.md](./prose-quirks.md).

## Core Principle

A comment describes the code **as it currently exists**: its contract,
preconditions, invariants, and non-obvious rationale. It is not a commit
message, code-review reply, or design history.

---

## 1. Scrub Momentary Process & Temporal Leakage

### 1.1 Diff narration
Comments that justify an edit against a prior version of the code become opaque
as soon as the diff is gone. Watch for markers such as *unchanged*, *as before*,
*previously*, *now uses*, *no longer*, *historical*, *new*, *migrated*, or
*the same X that Y used to compute*.

- **Bad:**
  ```cpp
  // Loop-invariant: the same product the inner residual formed on every
  // evaluation, so the denominator's operands (and rounding) are unchanged.
  // Only read when weight is nonzero, as before.
  const double scaled_weight = input.weight * unit_scale;
  ```
- **Good:** Delete the comment. A `const` outside a loop is visibly loop-invariant,
  and its equivalence to a prior implementation belongs in the commit message.

### 1.2 Point-in-time codebase claims
Facts about counts, caller locations, or struct layout rot quickly and are
rarely updated when the surrounding code changes.

- **Bad:**
  ```cpp
  /// Channel index. Null when the adapter was started without a
  /// --channel-types-json config — trailing default so every existing
  /// positional ToolContext{...} call site (this repo has 30+, mostly in
  /// tests) keeps compiling unchanged.
  const ChannelIndex *channels = nullptr;
  ```
  *(In practice, later fields get appended after `channels`, making "trailing
  default" false while the stale call-site count lingers.)*
- **Good:**
  ```cpp
  /// Channel/data-flow index. Requires --channel-types-json config; null otherwise.
  /// Defaulted for existing positional initializers (see #<refactor-issue>).
  const ChannelIndex *channels = nullptr;
  ```

### 1.3 Unlinked roadmap & compatibility remarks
- Do not mention unnamed future work (*"cross-tier routing is a named
  follow-up"*) or undocumented shims in comments.
- If code retains a temporary compatibility accommodation that a planned
  refactor will eliminate (a legacy overload, a defaulted struct field, or an
  adapter shim), link the comment to the tracking issue ID for that refactor so
  future contributors can check whether it is complete and delete both the
  accommodation and the comment.
- Conversely, remove arbitrary historical issue, PR, wave, or phase tags
  (`#412 Q3`, `Phase 2`, `Wave 3`) that only record when a feature was
  originally added.

---

## 2. Scope Discipline & Anti-Bloat

### 2.1 Do not enumerate current callers on a utility
Listing which callers currently share a helper couples its docstring to call
sites that may change, and usually leads to restating why a shared helper exists.

- **Bad:**
  ```cpp
  // Canonical, comma-joined spelling of a template argument list. One
  // definition shared by the indexer (recording explicit specializations)
  // and the analyzer (matching a TU's implicit instantiations against
  // them): both sides MUST print identically or the specialization-
  // visibility check can't join them.
  std::string formatTemplateArgs(...);
  ```
- **Good:**
  ```cpp
  // Guarantees consistent canonical spelling of a template argument list to support matching.
  std::string formatTemplateArgs(...);
  ```

### 2.2 Keep cross-function invariants in scope
Mention another function's invariant only if it explains an assumption that the
commented code directly relies on (for example, why a loop skips a range of
indices).

- **Bad:**
  ```cpp
  // A rule is batch-only iff it touches any batch queue. Mixed interactive/batch
  // rules are rejected by validate(): cross-tier routing is a named follow-up,
  // not something to infer from a weight vector.
  bool isBatchRule(const RoutingRule& r, std::size_t interactive_queues);
  ```
- **Good:**
  ```cpp
  // Returns true iff the rule targets any batch queue.
  // Assumes validate() has already rejected mixed interactive/batch rules.
  bool isBatchRule(const RoutingRule& r, std::size_t interactive_queues);
  ```
  *(Or just the first sentence if the assumption is not needed at the call site.)*

### 2.3 Keep struct comments focused on the data representation
Describe what the struct holds, its keying/merging semantics, and any omission
or sentinel rules. Move cross-module performance rationales (*"no second
frontend pass — this is what lets analyses X and Y stay out of group Z"*) to
architecture documentation or the pipeline stage that schedules the pass.

- **Bad:**
  ```cpp
  // Name-level per-function call summary, collected during the parse pass
  // itself (no second frontend pass — this is what lets the transitive
  // init-order and exception analyses stay out of the compute-heavy group).
  // Merged by qualified name across TUs, which deliberately conflates
  // overload sets: the consumers over-approximate, and their docs say so.
  // Only functions with something to say (a call, a global reference, or an
  // uncaught throw) get an entry.
  struct FunctionSummaryEntry { ... };
  ```
- **Good:**
  ```cpp
  // Summary of calls and references made by a function, collected during the
  // initial parse. One entry per qualified function name, meaning data for
  // overloads are merged together. Entries for pure leaf-level functions (no
  // throws, calls, or references) are omitted rather than stored as empty entries.
  struct FunctionSummaryEntry { ... };
  ```

---

## 3. Respect Self-Documenting Code

- **Do not duplicate adjacent code or error messages:** If a `throw` message,
  `assert`, type signature, or variable name already states the math or
  condition, do not repeat it in a paragraph directly above.
- **Keep the non-obvious intent:** Where code enforces a policy or boundary
  (such as rejecting malformed authored data at load time rather than treating
  it as a runtime error), state that intent briefly without repeating the check.

- **Bad:**
  ```cpp
  // Precompute the rotational extent and assert the static angle-table
  // bound. A shape whose farthest cell sits beyond kMaxRadiusCells
  // would step by >1 cell on the smallest representable rotation increment
  // (1/kAngleSteps turn) — unrepresentable under the 1-cell/tick limit. This is
  // an authoring invariant: fail loudly at load, same severity as an unknown
  // asset, rather than silently clamping geometry.
  shape.recompute_extent();
  if (shape.r_max > kMaxRadiusCells) {
    throw std::runtime_error("...exceeding the angle-table bound...");
  }
  ```
- **Good:**
  ```cpp
  // Authoring invariant: reject oversized shapes at load time.
  shape.recompute_extent();
  if (shape.r_max > kMaxRadiusCells) {
    throw std::runtime_error("...exceeding the angle-table bound...");
  }
  ```

---

## 4. Tone & Phrasing Specifics for Comments

- **No scolding or defensive addenda:** Remove phrases that lecture an
  imaginary reader or argue against unasked-for alternatives (*"not something
  to infer from..."*, *"and their docs say so"*, *"rather than silently
  clamping"*).
- **No garish emphasis:** Avoid ALL-CAPS (`MUST`, `ONLY`, `NOT`, `REPEAT`) and
  theatrical phrasing (*"fail loudly, same severity as..."*). State the
  requirement plainly.
- **Prefer positive conditions:** Write *"Requires `--channel-types-json`
  config"* rather than *"Null when the adapter was started without a
  `--channel-types-json` config."*
- **Replace folksy placeholders with technical terms:** Write *"pure leaf-level
  functions"* rather than *"functions with something to say."*
- **Retain `that` / `which` in dense technical clauses:** Code comments often
  chain domain nouns together; dropping `that` creates parse stumbles (*"the
  passes this job's scheduler runs"* → *"the passes that this job's scheduler
  runs"*).
- **Avoid unanchored forward references:** Do not refer to *"the denominator"*
  or *"the check below"* before the expression appears when the reader cannot
  tell what it names.

---

## Quick Decision Checklist for Each Comment Block

1. **Delete?** Does the comment only narrate a past diff, restate syntax/types,
   or duplicate an adjacent error message?
2. **Relocate?** Is this a cross-module architecture justification or constant
   definition that belongs on a type/constant or in `docs/` rather than at a
   call site?
3. **Link or drop?** Does it mention a temporary compatibility shim or future
   follow-up? Link a tracking issue ID or remove the remark.
4. **Compress?** Can the remaining contract, precondition, or invariant be
   stated in one or two plain declarative sentences without antithesis,
   scolding, em-dash parentheticals, or dropped `that`s?

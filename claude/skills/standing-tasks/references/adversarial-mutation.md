# Mutation Testing & Adversarial Blind Mutation Protocol

This playbook covers both **AST-level mutation tools** and the general
**Adversarial Blind Mutation Testing** multi-agent loop.

---

## 1. Tooling Policy (`&& <-> ||` Requirement)

Logical connector swaps (`&&` ↔ `||`, `and` ↔ `or`) catch some of the highest-
impact test gaps (missing multi-condition truth-table coverage, untested guard
clauses, broken short-circuit assumptions). Tool selection is strictly
contingent on reliable logical-operator mutation:

| Ecosystem | Tool | `&& <-> ||` Reliable? | Policy |
| :--- | :--- | :--- | :--- |
| **C / C++** | **Mull** (`mull-project/mull`) | **No** — removed `cxx_logical` mutators in v0.27.0 (PR #1115) due to LLVM IR CFG short-circuit instability | **Excluded.** Do **not** add Mull to C/C++ workflows unless upstream restores reliable `&& <-> ||` mutation. |
| **C / C++** | **Dextool Mutate** (`LCR`) | **Yes** (Clang AST + mutant schemata) | Optional when installed locally; otherwise use the Adversarial Blind Mutation loop below with explicit focus on boolean/guard logic. |
| **Rust** | **`cargo-mutants`** | **Yes** (source/AST `&&` ↔ `||`) | Approved for Rust repos (`megascope`, `pyRx`, `tidebreak`, `rust-codelabs`). |
| **TypeScript / JS** | **Stryker** (`LogicalOperator`) | **Yes** (AST `&&` ↔ `||`) | Approved for TS/JS repos (`linchpin`, `crust`, `chalkboard`). |
| **Python** | **`mutmut`** | **Yes** (CST/AST `and` ↔ `or`) | Approved for Python repos (`riftgarden`, `polity`, `loam`). |
| **All languages (incl. C++, GDScript, GLSL)** | **Adversarial Blind Mutation** | **Yes** (semantic + logical + domain invariants) | Primary universal protocol — catches deep semantic defects beyond syntactic operator flips. |

---

## 2. Adversarial Blind Mutation Testing Protocol

A three-role loop (**Mutator** → **Orchestrator** → **Blind Hardener**) where
the test author **never sees the mutated code diff**. This prevents tautological
or white-box mirror tests and forces genuinely behavioral test hardening.

### Isolation Topology

Create **two separate git worktrees** from the clean base commit:
1. `mutant-wt` — owned exclusively by the **Mutator** and **Orchestrator**.
   Never referenced or exposed to the Hardener.
2. `hardener-wt` — checked out on the accumulating test-hardening branch.
   The **Hardener** works strictly inside `hardener-wt` and sees only clean
   production code, existing tests, docs, and the Orchestrator's vetted
   high-level brief.

### Per-Cycle State Machine

Repeat for `cycles=N`, until `killed_mutants >= T`, until `time=Xm`, or
indefinitely:

#### Phase 1: Mutant Synthesis (`Mutator` subagent in `mutant-wt`)
Prompt the `Mutator` with the target module/subsystem, its docs/invariants, and
previously saturated areas from the ledger. The `Mutator` must:
1. Craft **one surgical production-code mutation** in `mutant-wt` that breaks
   intended behavior while compiling cleanly (under `-Werror` / clippy /
   typecheck) and **passing the full existing test oracle** (run with explicit
   `timeout`).
2. Prioritize high-signal fault classes:
   - Logical/guard flaws: `&&` ↔ `||`, dropped conjunct/disjunct, inverted
     short-circuit or negated guard.
   - Boundary & off-by-one errors: `<` ↔ `<=`, wrong index clamping, empty /
     single-element / ceiling edge cases.
   - Ordering & tie-breaking: reversed priority, unstable sort, dropped
     deduplication.
   - State lifecycle & cleanup: skipped cache invalidation, stale view/buffer
     reuse, partial rollback on error/Undo.
   - Domain invariants: broken conservation/monotonicity, wrong sign/unit,
     wrong exit code or suppression handling.
3. Return to the Orchestrator:
   - Exact diff (`git diff` in `mutant-wt`) + confirmation that the oracle
     passed.
   - **High-level behavioral description** of what contract/behavior is now
     broken and under what conceptual scenario (independent of exact line
     numbers or implementation details).

#### Phase 2: Orchestrator Vetting Gate (`Orchestrator`)
Inspect the `Mutator`'s diff and **reject** the mutant (retry Phase 1, max 3
tries) if any of the following hold:
- **Equivalent mutant:** behavior is identical across all valid inputs
  (unreachable dead branch, redundant defensive check, pure optimization).
- **Unspecified / cosmetic behavior:** only alters debug log text, internal
  telemetry, or intentionally unspecified tie-breaking.
- **Doesn't actually survive:** re-verify the test oracle passes on `mutant-wt`
  (catch flaky tests or unbuilt targets).

If vetted as a **genuine surviving behavioral bug**:
- Write a **diff-blind hardening brief** for the `Hardener`:
  - Name the subsystem/public API and the **intended behavioral contract or
    edge-case interaction** that lacks test coverage (derived from the high-
    level description).
  - **Strict redaction rule:** NEVER include the mutant diff, exact mutated
    line number, mutated operator/expression, or "change `&&` to `||` on line
    142". Frame purely in terms of observable behavior and invariants.

#### Phase 3: Blind Test Hardening (`Hardener` subagent in `hardener-wt`)
Launch/message the `Hardener` inside `hardener-wt` with **only** the redacted
behavioral brief (explicitly forbidding inspection of `mutant-wt` or any
external branch/tmp directory):
1. Write focused, idiomatic behavioral test(s) covering the contract/edge case.
2. Run the test oracle in `hardener-wt` (with `timeout`) to verify the new
   test(s) **pass on clean production code** and do not rely on brittle private
   internals.
3. Return the test diff and summary to the Orchestrator.

#### Phase 4: Cross-Verification & Kill Check (`Orchestrator`)
1. Confirm the new test(s) **PASS** on clean `hardener-wt`.
2. Export the test-only diff from `hardener-wt` and apply it onto `mutant-wt`
   (which still holds the production mutation), then run the test oracle with
   `timeout`:
   - **KILLED (oracle fails on `mutant-wt`, passes on clean `hardener-wt`):**
     1. Commit the new test(s) on `hardener-wt`'s hardening branch with a
        concise behavioral commit message (never referencing "mutant").
     2. Reset `mutant-wt` to match the updated `hardener-wt` HEAD so later
        cycles cannot re-discover the same gap.
     3. Log the kill in the ledger (`cycle`, `module`, `fault_class`,
        `high_level_gap`, `test_added`, `attempts`) and increment
        `killed_mutants`.
   - **SURVIVED (oracle still passes on `mutant-wt`):**
     1. Revert the test diff from `mutant-wt` (keep or refine on `hardener-wt`
        only if useful).
     2. Send the `Hardener` **one level sharper** behavioral feedback describing
        what aspect of the observable interaction was still left unconstrained
        (still **without** showing the code diff or line!).
     3. Repeat Phase 3 up to `max_hardener_attempts = 3`.
     4. If still surviving after 3 blind attempts, re-check whether the mutant
        was subtly equivalent/unobservable; if so, reject and log as dead end,
        otherwise log as `unclosed-gap` and move to the next cycle.

### Cleanup
When the stopping threshold is reached (or on interrupt), remove `mutant-wt`
completely (`git worktree remove --force`) so no mutated production code can
ever be mistaken for a real change. Keep only the clean test-hardening branch
in `hardener-wt`!

---

## 3. AST-Tool Assisted Mutation Loop (Rust / TS / Python / optional Dextool)

When running an AST-level mutator (`cargo-mutants`, `Stryker`, `mutmut`, or
`dextool mutate --mutant lcr`):
1. Scope to one module or diff slice per cycle (`--file`, `-m`, `--mutate`)
   with an explicit `timeout`.
2. Prioritize surviving **logical (`&&`/`||`, `and`/`or`)** and **boundary**
   mutants first before arithmetic/literal mutants.
3. Vet each survivor for equivalence before adding tests (record confirmed
   equivalent mutants in the dead-end ledger rather than writing brittle tests).
4. Optional hybrid mode: feed surviving AST-tool mutants into **Phase 2–4** of
   the Adversarial Blind protocol above (Orchestrator translates the surviving
   mutant into a diff-blind behavioral brief for a Hardener subagent!).

# Universal Monotonic Execution Contract

Every standing task — whether indefinite or bounded by a metric threshold —
must obey this contract so unsupervised runs never create review debt, broken
branches, or VCS clutter.

## 1. Non-Destructive Isolation

- **Never mutate a dirty primary checkout.** Before editing code, create an
  isolated git worktree off the repo's clean default branch (or user-specified
  base ref):
  ```bash
  git -C "$REPO" worktree add -b "standing/<slug>-$(date +%Y%m%d-%H%M)" \
    "/tmp/standing-<repo>-<slug>" HEAD
  ```
- **Respect special repo branch contracts.** For example, in `rust-codelabs`,
  `main` holds starter skeletons and `solutions` holds reference answers —
  never merge or leak between them.
- **No unrequested pushes.** Unless a repo's `AGENTS.md` explicitly authorizes
  routine pushes, keep commits local on the standing branch or open a Draft PR
  only when the user opted into PR creation.

## 2. Subprocess Timeouts & Watchdog Wakeups

- **Every waited-on command must have an explicit timeout:** wrap builds,
  tests, fuzzers, benchmarks, headless Godot/Blender/Playwright runs in
  `timeout <N>s ...`.
- **Watchdog wakeups for subagents / async jobs:** whenever delegating a phase
  (e.g., `Mutator` / `Hardener` subagents, background fuzzing or builds),
  always arm a time-based watchdog timer (`schedule` with `DurationSeconds` and
  `TimerCondition="any"` or sender ID) before yielding so stalled workers are
  detected and recovered automatically.

## 3. Baseline & Ratchet Gate

1. Run the protocol's `oracle` command on the clean worktree before cycle 1.
   If the baseline itself is red, **stop and report** rather than masking
   existing failures.
2. Each cycle makes **one focused hypothesis** (single module, single check
   family, single algorithmic swap, single surviving mutant).
3. After the change, run the full verification oracle (and benchmark/metric
   evaluator when applicable):
   - **Pass + metric strictly improved** → commit cleanly on the standing
     branch (or record in the proof bundle), update the ledger, advance to next
     cycle.
   - **Fail, flaky, or below threshold** → immediately `git checkout -- .` /
     `git clean -fd` in the trial worktree, record the dead end in the ledger
     with *why* it failed, and move on.
4. **Never weaken tests, golden guards, or invariants** to make a candidate
   pass.

## 4. Dead-End Ledger & VCS Hygiene

- **Never commit ephemeral notes, plans, or experiment logs into VCS** (blocked
  by `~/.git-hooks/checks/04-ephemeral-docs.sh`).
- Store per-session cycle ledgers in untracked scratch space:
  `~/.cache/standing-tasks/<repo>/<protocol-slug>.jsonl` (or `.md`), and
  promote durable multi-session findings or dead-end summaries into a single
  tracking **GitHub Issue** (`gh issue comment`) when desired.
- Each ledger entry records:
  - `timestamp`, `cycle`, `target`, `hypothesis`, `metric_before`,
    `metric_after`, `verdict` (`kept` | `reverted` | `rejected` | `blocked`),
    `evidence` (command + summary), and `reason` (for dead ends).
- Before starting cycle 1, read the existing ledger so agents do not burn quota
  re-testing known dead ends.

## 5. Complexity & Diff Budget

- Keep each landed commit / PR focused on **one concern** (target <200 LOC
  production diff unless the protocol explicitly allows mechanical warning
  fixes across a module).
- Zero unrelated formatting churn outside touched lines.
- For performance optimizations, reject changes whose complexity cost outweighs
  the measured gain (default floor: ≥5% improvement on the targeted hot path or
  ≥10% reduction in hot-path allocations/peak RSS, with zero accuracy loss).

## 6. Autonomy Tiers

Each protocol declares a `tier`:
- `pr-ready` — Small, self-contained, provably safe improvements (new
  regression tests, killed mutants, warning-flag ratchets, verified bug fixes).
- `draft-pr` — Changes needing human judgment on tradeoffs, accompanied by a
  proof bundle (benchmark table, profiler excerpt, before/after reproducer).
- `issue-only` — Confirmed, minimized, bisected bugs or design findings where
  the right fix involves a product/API decision.
- `research-doc` — Verified literature/theory write-ups (published as a GitHub
  Issue or appended to an approved bibliography doc with full provenance).
- `scratch-ledger` — Isolated bake-off experiments; losers are auto-discarded
  and only proven winners are promoted to `draft-pr`.

## 7. Stopping Conditions & Hard Stops

Evaluate after every cycle:
- `indefinite`: keep looping until interrupted or quota budget is reached;
  checkpoint every `N` wins (default 3–5) with a concise progress report.
- `cycles=N`: stop after `N` completed cycles.
- `time=Xm`: stop before starting a new cycle once elapsed wall time exceeds
  `X` minutes.
- `<metric>>=V` / `<metric><=V`: stop once the target metric crosses `V`.
- **Hard stop on ambiguity:** if further progress requires altering public API
  contracts, product semantics, or visual taste, log the blocker in the ledger
  and advance to the next queue item (or halt cleanly if no unambiguous targets
  remain).

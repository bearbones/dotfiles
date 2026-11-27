---
name: standing-tasks
description: >-
  Discover standing autonomous, monotonic-value task protocols across local
  repositories and dotfiles, present a filterable menu, and launch unsupervised
  execution loops (indefinite or threshold-bounded) for performance
  optimization, own/upstream fuzzing, adversarial blind & AST mutation testing,
  sanitizer sweeps, algorithm bake-offs, stricter static warning compliance,
  and theory research pulls. Use when the user wants to burn spare quota,
  pick an unsupervised standing task, or run a repo protocol to a metric
  threshold.
---

# Standing Autonomous Tasks

Gathers durable `docs/standing-protocols.md` playbooks from repositories under
`~/git/` plus cross-repo global protocols, presents a structured menu, binds a
stopping condition, and runs an isolated, oracle-gated loop that yields
strictly monotonic value without human micromanagement.

## Step 1: Discover & Present the Menu

Run the zero-dependency discovery script:

```bash
python3 ~/.claude/skills/standing-tasks/scripts/discover.py menu
```

Optional filters:

```bash
python3 ~/.claude/skills/standing-tasks/scripts/discover.py menu --by repo
python3 ~/.claude/skills/standing-tasks/scripts/discover.py menu --category fuzzing
python3 ~/.claude/skills/standing-tasks/scripts/discover.py menu --repo vycor-cpp
python3 ~/.claude/skills/standing-tasks/scripts/discover.py menu --scope upstream-deps
python3 ~/.claude/skills/standing-tasks/scripts/discover.py --json
```

If the user is checking quota before picking a task, also surface cached usage:

```bash
~/git/personal-utils/quota/quota.py show --cached 2>/dev/null || true
```

Present the menu clearly grouped by **category** (default) or **repo**, showing
for each item: `id`, `category`, `scope`, `metric`, `default_stop`, `tier`, and
`summary`. Ask the user to choose:
1. One or more protocol `id`s (e.g., `vycor-cpp/fuzz-own`, `chymera/bakeoff`,
   `global/theory-research-pull`).
2. A **stopping condition**:
   - **Indefinite**: loop continuously until interrupted or quota budget ends,
     checkpointing each verified win cleanly.
   - **Threshold-bounded**: stop once a concrete metric hits target (e.g.,
     `cycles=5`, `killed-mutants>=3`, `speedup>=8%`, `warnings=0`,
     `crashes>=1`, `time=45m`, `notes>=2`).
3. Optional scope narrowing (specific module, upstream crate/lib, or research
   question).

## Step 2: Load the Repo Protocol & Shared Playbook

Inspect the full repo-specific protocol before touching any code:

```bash
python3 ~/.claude/skills/standing-tasks/scripts/discover.py --show <protocol-id>
```

Then read **only** the relevant shared reference playbook(s):
- **Always read first:** [execution-contract.md](./references/execution-contract.md)
  (worktree isolation, dead-end ledger, subprocess timeouts, watchdog wakeups,
  ratchet gates, tiered outputs).
- By category:
  - `mutation` → [adversarial-mutation.md](./references/adversarial-mutation.md)
  - `fuzzing` → [fuzzing-upstream-and-own.md](./references/fuzzing-upstream-and-own.md)
  - `sanitizers` or `warnings` → [sanitizer-and-warning-ratchets.md](./references/sanitizer-and-warning-ratchets.md)
  - `perf` or `bakeoff` → [perf-and-bakeoffs.md](./references/perf-and-bakeoffs.md)
  - `research` → [theory-research-pulls.md](./references/theory-research-pulls.md)
- Cross-repo catalog: [global-protocols.md](./references/global-protocols.md)

## Step 3: Execute the Monotonic Loop

Follow [execution-contract.md](./references/execution-contract.md) strictly:
1. **Isolate work** in a dedicated git worktree (never edit a dirty primary
   checkout or an active feature branch in place).
2. **Establish a verified baseline** by running the protocol's `oracle` command
   with an explicit `timeout <N>s ...` wrapper.
3. **Run cycles** according to the category playbook, logging every attempt
   (wins *and* dead ends) to an untracked scratch ledger or GitHub Issue so
   later runs never repeat failed hypotheses.
4. **Ratchet & checkpoint**: keep only changes that pass the oracle and
   strictly improve the protocol's metric; auto-revert everything else. Emit
   outputs at the protocol's declared `tier` (`pr-ready`, `draft-pr`,
   `issue-only`, `research-doc`, or `scratch-ledger`).
5. **Honor the stop rule**: after each cycle, evaluate the user's metric/time
   threshold (or continue cleanly if `indefinite`), and leave the worktree and
   ledger clean on exit.

## Validation

To verify all protocol docs across local repos parse cleanly and comply with
the ephemeral-docs pre-commit hook:

```bash
python3 ~/.claude/skills/standing-tasks/scripts/discover.py --validate
```

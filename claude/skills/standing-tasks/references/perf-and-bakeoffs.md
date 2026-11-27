# Performance Optimization Ratchet & Algorithm Exploration Bake-Offs

Both protocols enforce strict quantitative evidence, data-oriented design
hygiene, and automatic discarding of losers.

---

## 1. Performance Optimization Ratchet

Align every optimization candidate with the global Data-Oriented Design policy:
- **Topology-driven data flow:** materialize derived planes once where upstream
  state mutates; ban hidden per-element reductions inside accessors.
- **Zero hot-path heap allocations:** reuse persistent arenas/workspaces and
  swap buffers instead of allocating temporary vectors/maps/sets in inner loops.
- **`noexcept` hot paths & boundary validation:** validate inputs once at
  entry; use debug `assert` inside kernels.
- **SIMD / GPU / cache-friendly layout:** flat contiguous SoA planes,
  precomputed reciprocals, predictable branchless inner loops.

### Closed Optimization Loop
1. **Profile first (never guess):**
   - Run the repo's benchmark / zone profiler (`--bench-json` + `bench_analyze.py`,
     `scripts/bench.py`, `cargo bench`, `perf stat`, `dhat`/`heaptrack`,
     `vitest`/`tsx` bench script, or `~/git/megascope-demos`).
   - Record baseline metrics over multiple deterministic iterations (median +
     IQR / min + hardware counters or allocation counts, pinned single-thread
     when required, e.g., `OMP_NUM_THREADS=1`).
2. **Ensure coverage before optimizing:**
   - If the top hotspot lacks a deterministic microbenchmark or golden
     equivalence check, add the benchmark/guard *first* as its own clean win.
3. **One surgical hypothesis per cycle:**
   - Check the dead-end ledger so you don't retry a previously failed idea.
   - Implement the change cleanly in the isolated worktree.
4. **Verify equivalence & measure delta:**
   - Run the full test oracle (including determinism, golden hashes, and
     sanitizers where fast).
   - Re-run the exact same benchmark command back-to-back with baseline
     (A/B/A interleaved when wall-clock noise matters).
5. **Accept / Reject Gate:**
   - **KEEP** only if:
     1. Full test oracle & equivalence checks pass (zero accuracy/determinism
        regression).
     2. Measured gain beats the complexity floor (default: **≥5% faster** on
        the targeted hot path/suite OR **≥10% fewer allocations / peak RSS**).
     3. Code remains clean, maintainable, and within the diff budget.
   - **REVERT** immediately otherwise, and log the hypothesis + numbers in the
     dead-end ledger.
6. **Output (`draft-pr`):** include a compact proof bundle in the commit/PR
   body: benchmark command, before/after table (median, spread, allocations or
   instructions), equivalence verification summary, and profiler excerpt.

---

## 2. Algorithm Exploration Bake-Offs

Use when comparing fundamentally different algorithms, data structures,
solvers, preconditioners, heuristics, or rendering kernels where multiple
candidates may fail or trade off speed vs accuracy/memory.

### Protocol (`scratch-ledger` → promote winners to `draft-pr`)
1. **Define the Bake-Off Rubric upfront** (logged at the top of the ledger):
   - Problem & baseline implementation.
   - Evaluation suite (representative inputs, edge cases, scaling sizes).
   - Primary & secondary metrics (e.g., wall time, iteration count, L2/L∞
     residual or error, memory footprint, determinism, code complexity).
   - Hard disqualifiers (e.g., NaN/Inf, lost conservation, broken determinism,
     OOM, >2× complexity without >20% gain).
2. **Benchmark Baseline** cleanly in a fresh worktree and freeze baseline
   numbers.
3. **Prototype Candidates sequentially (or in parallel worktrees):**
   - Each candidate gets its own temporary branch/worktree off the frozen base.
   - Keep prototypes minimal and faithful to the algorithm (avoid tuning magic
     constants to overfit one fixture).
   - Run the identical evaluation rubric with explicit `timeout`.
4. **Update the Bake-Off Ledger** (`~/.cache/standing-tasks/<repo>/bakeoff-<topic>.md`):
   ```markdown
   | Candidate | Primary Metric | Secondary Metric | Accuracy / Oracle | Verdict | Notes |
   ```
5. **Auto-discard losers, promote only clear winners:**
   - Delete losing worktrees/branches (`git worktree remove --force`), keeping
     their measurements and failure modes in the ledger so future sessions
     don't repeat them.
   - If a candidate decisively beats baseline on the rubric with acceptable
     complexity, polish it into a clean `draft-pr` branch with the full
     bake-off comparison table attached.
   - If no candidate beats baseline, stop cleanly with a concise negative-result
     summary in the ledger (or tracking GitHub Issue) — negative results with
     hard numbers are still monotonic value!

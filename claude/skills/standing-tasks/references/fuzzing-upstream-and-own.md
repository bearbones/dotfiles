# Fuzzing Protocol (Own Code & Upstream Dependencies)

Structured loop for coverage-guided fuzzing, differential/metamorphic fuzzing,
and targeted upstream-dependency API-surface fuzzing.

---

## 1. Own-Code Fuzzing

### Modes
- **Coverage-guided binary/parser fuzzing:**
  - C/C++: Clang libFuzzer (`-fsanitize=fuzzer,address,undefined`, `-timeout=30`,
    `-rss_limit_mb=4096`).
  - Rust: `cargo fuzz` (libFuzzer + ASan/UBSan) or `proptest` / `bolero`.
- **Differential & metamorphic property fuzzing:**
  - Compare two implementations that must agree (e.g., TS simulation vs Python
    oracle in `linchpin`, SIMT interpreter vs scalar `express()` in
    `riftgarden`, `--threads 1` vs `--threads N` in `pyRx`/`megascope`, scalar
    vs SIMD/GPU kernels in `chymera`).
  - Check algebraic/domain invariants (round-trip encode/decode, undo
    reversibility, conservation laws, monotonicity, manifold geometry, zero
    NaN/Inf).

### Monotonic Cycle
1. **Seed & warm corpus:** build/regenerate seeds from current fixtures; load
   cached corpus from `~/.cache/standing-tasks/fuzz/<repo>/<target>/` (never
   commit raw large corpora into VCS unless the repo tracks minimized seeds).
2. **Bounded fuzzing slice:** run for `T` minutes per target (default 10–20m,
   always wrapped in `timeout`), writing crashing/hanging/OOM inputs to an
   untracked artifact directory.
3. **Corpus minimization:** if no crash occurred, merge and minimize newly
   discovered coverage inputs (`-merge=1` for libFuzzer) back into the cache
   directory and log edge/feature coverage delta.
4. **Crash triage, minimization & regression fix:**
   - Reproduce deterministically on the saved artifact.
   - Minimize the input (`-minimize_crash=1` for libFuzzer, `creduce`/shrinking
     for structured/property inputs).
   - Diagnose root cause; confirm it is a genuine bug (not harness misuse).
   - Write a **standalone unit regression test** that reproduces the bug
     without the fuzzer (must FAIL before the fix, PASS after).
   - Apply the minimal fix, run the full repo test oracle + sanitizer suite,
     and commit cleanly as a `pr-ready` or `draft-pr` change.
5. **Harness expansion (when existing targets saturate):** if coverage plateaus
   for 2 consecutive slices, add a new fuzz harness or property generator for
   an uncovered parser/decoder/boundary in the repo (verify it builds cleanly
   and finds edges before counting as a win).

---

## 2. Upstream-Dependency Fuzzing

Fuzz the **exact API surface, data shapes, and feature flags** that our
repositories invoke in upstream libraries — never generic random fuzzing of
unrelated upstream features.

### Scoping Rule
1. Inspect the downstream repo's call sites into the upstream library (e.g.,
   `vycor-cpp` → `megascope` C FFI / Clang `ASTMatchers` / `llvm::json`;
   `pyRx` → `rustpython-ruff_python_parser`; `megascope` → `bincode` /
   `memmap2` / `globset`; `tidebreak` → `hecs` / `macroquad`; `chymera-godot`
   → `godot-cpp`; `riftgarden`/`polity` → `numpy`/`scipy`).
2. Build an **isolated scratch harness** under
   `~/.cache/standing-tasks/upstream-fuzz/<dep>/<surface>/` (outside any git
   working tree!) pinned to the exact version in `Cargo.lock`, `package-lock`,
   submodule commit, or installed toolchain.
3. Run bounded fuzzing slices with sanitizers (ASan/UBSan or `cargo miri` for
   Rust `unsafe` APIs) and explicit `timeout`.

### Reporting & Triage Gate (Zero Noise Upstream)
If a crash, panic, UB, OOM, or hang triggers inside an upstream dependency:
1. **Verify contract compliance:** check the upstream library's documented
   preconditions (`# Safety` docs, input bounds, version changelog). If our own
   code violated a precondition, turn it into a **downstream** bug fix + test!
2. **Minimize to a tiny standalone MRE** (<50 lines, zero downstream code) that
   reproduces on the latest upstream release/HEAD.
3. **Deduplicate upstream:** search upstream GitHub issues (`gh search issues
   --repo <owner>/<repo> ...`) to confirm it is not already reported or fixed
   in a newer release.
4. **Tiered output (`issue-only` or `draft-pr`):**
   - Never file upstream issues/PRs autonomously without user review!
   - Instead, produce a clean **ready-to-file upstream bug report** (minimized
     reproducer, stack trace / sanitizer output, exact version, root-cause
     analysis, optional patch diff) in `~/.cache/standing-tasks/upstream-fuzz/reports/`
     AND (if relevant) a defensive workaround + regression test in our
     downstream repo on a draft branch.

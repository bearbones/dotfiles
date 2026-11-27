# Sanitizer Sweeps & Stricter Static Warning Compliance

Two high-leverage monotonic ratchets: catching dynamic UB/memory/concurrency
bugs at runtime, and permanently locking stricter static checks into build/CI
configs.

---

## 1. Sanitizer & Miri Sweeps

### Targets by Language
- **C / C++:**
  - `ASan + UBSan + LSan`: `-fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=undefined` (test under both Clang and GCC when presets exist, e.g., `chymera`'s `clang-asan` vs GCC `asan`).
  - `TSan`: `-fsanitize=thread -fno-omit-frame-pointer` (cannot combine with ASan; run separately on multi-threaded / parallel test suites and stress workloads).
  - `MSan` / `Valgrind`: optional uninitialized-memory sweep when an instrumented stdlib or Valgrind is available.
- **Rust:**
  - **`cargo miri test`** (installed locally): mandatory for any crate with `unsafe` code, FFI boundaries (`megascope/src/ffi.rs`, `rust-codelabs` labs `08-ffi`/`11-dod-buffers`), raw pointer/slice manipulation, or alignment-sensitive deserialization. Run with `MIRIFLAGS="-Zmiri-strict-provenance"` when feasible.
  - **Nightly Rust sanitizers:** `RUSTFLAGS="-Z sanitizer=address"` or `"-Z sanitizer=thread"` on targeted multi-threaded suites (`rayon` determinism tests in `megascope`/`pyRx`).
- **Godot / Headless Engines:**
  - Treat any `SCRIPT ERROR`, `ERROR:`, leak warning (`ObjectDB instances leaked at exit`), or unhandled warning in headless test runs as a hard sanitizer-equivalent failure. Always verify scripts compiled (`get_script() != null`) and wrap in `timeout`.

### Sweep Loop
1. Run the target sanitizer configuration across the full test suite + stress/corpus/headless scenarios (bounded with explicit `timeout`).
2. If existing suites are 100% clean, **expand stress inputs** (multi-threaded concurrency stress under TSan, malformed/boundary inputs under ASan/UBSan, FFI pointer/null/empty-slice edge cases under Miri).
3. For every real finding:
   - Minimize to a deterministic unit test that triggers the sanitizer before the fix.
   - Apply the minimal root-cause fix (never add broad suppressions unless genuinely third-party and documented).
   - Re-verify under both sanitized and release builds before committing (`pr-ready`).

---

## 2. Stricter Static Warning Compliance Ratchet

Permanently raise the static-check floor one flag, lint group, or module at a
time so regressions can never re-enter.

### Escalation Ladders by Ecosystem
- **C / C++:**
  1. Compiler flags with `-Werror`: `-Wall -Wextra` → `-Wpedantic` → `-Wshadow` → `-Wconversion -Wsign-conversion` → `-Wnon-virtual-dtor` → `-Woverloaded-virtual` → `-Wnull-dereference` → `-Wformat=2`.
  2. Dual-compiler parity (GCC + Clang).
  3. `clang-tidy` check groups (one check or small group per PR): `bugprone-*`, `performance-*`, `modernize-use-override` / `modernize-use-nullptr`, `readability-const-return-type`, `cppcoreguidelines-narrowing-conversions`.
- **Rust:**
  1. Remove existing `allow` overrides in `Cargo.toml` / source where safe.
  2. `cargo clippy --all-targets -- -D warnings` → incremental `clippy::perf`, `clippy::undocumented_unsafe_blocks`, `clippy::missing_safety_doc`, `clippy::cast_possible_truncation`, selected `clippy::pedantic` lints.
- **TypeScript / JavaScript:**
  1. `tsconfig.json`: `strict: true` → `noUncheckedIndexedAccess: true` → `noImplicitOverride: true` → `noUnusedLocals: true` → `noUnusedParameters: true` → `exactOptionalPropertyTypes: true` → `noFallthroughCasesInSwitch: true`.
  2. ESLint: stricter `@typescript-eslint` type-aware rules, hot-path/portable-subset AST restrictions, zero `eslint-disable` without justification.
  3. Plain JS repos (no build step, e.g., `chalkboard`): zero-runtime-dep `tsc --allowJs --checkJs --noEmit` via JSDoc annotations.
- **Python:**
  1. `ruff check`: `["E", "F", "I", "W"]` → add one group at a time: `B` (bugbear), `UP` (pyupgrade), `SIM` (simplify), `PERF` (perflint), `NPY` (NumPy), `RUF`.
  2. Static typing: `mypy` / `pyright` gradually tightened module-by-module.
- **GDScript (Godot 4):**
  1. Explicit static types on variables, parameters, and return types.
  2. Promote high-signal GDScript warnings in `project.godot` (`untyped_declaration`, `unsafe_property_access`, `unsafe_method_access`, `shadowed_variable`, `unused_variable`, `return_value_discarded`) verified via headless parse gate.

### Ratchet Rules (Critical!)
- **One flag / lint group per commit/PR**, capped at a clean reviewable diff.
- **Fix real defects, don't blindly silence:** never insert `[[maybe_unused]]`, `#[allow(...)]`, `# noqa`, `@ts-ignore`, or unchecked `static_cast` just to hush a warning without verifying semantics. If a lint produces mostly false-positive noise on idiomatic code, reject that lint in the dead-end ledger and move to the next candidate.
- **Lock it in:** once a flag/lint passes cleanly, enable it in `CMakeLists.txt` / `Cargo.toml` / `tsconfig.json` / `pyproject.toml` / `eslint.config.js` / `project.godot` so CI enforces the new floor forever.

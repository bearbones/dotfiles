---
repo: global
domain: cross-repo
languages: [cpp, rust, python, typescript, gdscript]
primary_oracle: "per-target"
---

# Global & Cross-Repo Standing Protocols

Cross-cutting autonomous protocols that span multiple repositories or target
shared external ecosystems rather than a single repo's build tree.

## Protocol: Cross-Repo Theory Research Pulls & Synthesis
- **id**: `global/theory-research-pull`
- **category**: `research`
- **scope**: `theory`
- **metric**: `verified-writeups`
- **default_stop**: `notes=2 | indefinite`
- **tier**: `research-doc`
- **oracle**: `web-verified citations (DOI/arXiv/URL) + local file grounding`
- **summary**: Pull and verify primary literature across game/puzzle design, UX & pedagogy, simulation/CFD, shaders/geometry, acoustics, and static analysis; write concrete applied memos mapped to local repos.

### Domain Tracks
- **Game & Puzzle Design** (`linchpin`, `tidebreak`, `handloom`, `marrow`):
  state-space puzzle theory, visual affordances & sightlines, Lanchester/invest-vs-defend
  pacing, tactile craft vs automation loops, roguelike build synergies.
- **UX & Explorable Pedagogy** (`chalkboard`, `chymera-godot`, `linchpin`, `working-models`):
  explorable explanations, trace-driven algorithm visualization, mobile-first touch
  ergonomics, scientific-instrument UI, 9:16 didactic shot choreography.
- **Simulation & Numerical Methods** (`chymera`, `riftgarden`, `loam`, `polity`):
  multiphase/granular CFD, sparse linear preconditioners, developmental GRNs &
  matched passive controls, FDTD/modal acoustics, state-space econometric smoothers.
- **Graphics, Shaders & Computational Geometry** (`GL-Demo-Garden`, `crust`, `chymera-godot`, `loam`):
  80s anime/NPR contour antialiasing, fluid/optical post-processing, rigid-foldable
  origami & crystalline growth, planar/spatial clockwork linkage kinematics.
- **Static Analysis & Compilers** (`vycor-cpp`, `megascope`, `pyRx`, `llvm-project`):
  whole-program call-graph precision, C++ ODR/ABI checks, incremental indexing,
  lossless CST rewriting, Clang Sema/clang-tidy diagnostics.

Follow `references/theory-research-pulls.md` strictly (zero fabricated
citations; write to `~/.cache/standing-tasks/research/` or a `research` GitHub
Issue).

## Protocol: Shared Upstream Ecosystem Fuzzing
- **id**: `global/upstream-oss-fuzz`
- **category**: `fuzzing`
- **scope**: `upstream-deps`
- **metric**: `minimized-upstream-bugs`
- **default_stop**: `time=30m/dep | bugs>=1 | indefinite`
- **tier**: `issue-only`
- **oracle**: `isolated scratch harness under ASan/UBSan or cargo-miri`
- **summary**: Fuzz exact API surfaces used across our repos in shared upstream dependencies (LLVM/Clang, ruff_python_parser, bincode, memmap2, hecs, macroquad, godot-cpp, NumPy/SciPy, Three.js, ajv) in isolated scratch harnesses.

### Priority Targets
- `rustpython-ruff_python_parser` (used by `pyRx`) — malformed Python 3.12–3.15 syntax, PEP 810 lazy imports, extreme nesting.
- `bincode` / `memmap2` / `globset` (used by `megascope` & `pyRx`) — adversarial snapshots, truncated/oversized length prefixes, glob backtracking.
- `hecs` / `macroquad` (used by `tidebreak`) — rapid archetype churn/despawn under Miri, audio/WASM resize edge cases.
- `LLVM / Clang` (`clang::tooling`, `llvm::json`, `ASTMatchers`, Sema warnings — used by `vycor-cpp` and `~/git/llvm-project`) — malformed C++20/23 templates, non-UTF8 paths, deep macro expansions.
- `godot-cpp` (used by `chymera-godot`) — GDExtension packed-array lifetimes, zero-size buffers, RID teardown.
- `NumPy / SciPy` (used by `riftgarden`, `polity`, `loam`) — SIMD dispatch divergence (`NPY_DISABLE_CPU_FEATURES`), extreme conditioning/subnormals.

Follow `references/fuzzing-upstream-and-own.md` §2. Never file upstream issues
automatically; produce ready-to-file minimized reports under
`~/.cache/standing-tasks/upstream-fuzz/reports/`.

## Protocol: Megascope 10-Repo Polyglot Benchmark Suite
- **id**: `global/megascope-10repo-bench`
- **category**: `perf`
- **scope**: `cross-repo`
- **metric**: `total-index-and-check-wall-s`
- **default_stop**: `speedup>=5% | cycles=5 | indefinite`
- **tier**: `draft-pr`
- **oracle**: `~/git/megascope-demos benchmark harness + cargo test (megascope, pyRx) + ctest (vycor-cpp)`
- **summary**: Profile and optimize end-to-end whole-program indexing and checking across the 10-repo polyglot corpus in ~/git/megascope-demos (fmt, spdlog, json, httpx, instructor, click, rich, pybind11, chymera, vycor-cpp).

### Grounding
- Harness root: `~/git/megascope-demos` (`BENCHMARKS.md`, `explore.py`, `generate_catalog.py`, `repos/`, `results/`).
- Participating repos: `~/git/megascope`, `~/git/vycor-cpp`, `~/git/pyRx`.
- Invariants: preserve bit-for-bit snapshot & diagnostic determinism across
  `--threads 1` vs `--threads N` and identical exit codes/envelopes.
- Follow `references/perf-and-bakeoffs.md` §1; keep changes scoped to one repo
  per draft PR with before/after 10-repo table.

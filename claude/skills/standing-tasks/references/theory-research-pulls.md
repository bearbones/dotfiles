# Theory Research Pulls & Applied Write-Ups Protocol

Standing protocol for autonomously researching primary literature and
practitioner theory — **game & puzzle design, UX & interactive pedagogy,
simulation & numerical methods, graphics/shaders/computational geometry,
acoustics/DSP, static analysis/compilers, and political economy** — and
synthesizing actionable, rigorously verified write-ups grounded in specific
repositories.

---

## 1. Strict Provenance & Anti-Fabrication Rules

Inspired by `chymera/docs/bibliography.md`:
1. **Never fabricate or approximate a citation.** Every paper, book, standard,
   GDC talk, or blog post cited MUST be verified during the session via
   `search_web` (or authoritative local files) with exact title, authors, year,
   venue/publisher, and a verified **DOI, arXiv ID, ISBN, or canonical URL**.
2. **Distinguish peer-reviewed vs practitioner lineages honestly.** Many game
   design, falling-sand, UX, and shader techniques originate in GDC talks,
   postmortems, or engineering blogs rather than academic journals. Label them
   plainly as practitioner/engineering sources — never force a tenuous academic
   citation.
3. **Verify claims against the codebase.** Before recommending a technique or
   critiquing an architecture, read the actual modules/docs in the target repo
   so every observation references real files, constraints, and existing ADRs.
4. **No generic encyclopedia summaries.** Every write-up must answer: *"What
   concrete problem, design question, or failure mode in `<repo>` does this
   theory illuminate, and what falsifiable experiment or design rule follows?"*

---

## 2. Research Pull Workflow (One Focused Topic per Cycle)

1. **Select a Concrete Question** from:
   - The repo's `docs/standing-protocols.md` research backlog,
   - Open GitHub Issues / bibliography gaps (e.g., `chymera/docs/bibliography.md`
     §18 Gaps, `polity/docs/dataset-shopping-list.md`, `working-models`
     standing episode pitches), or
   - A user-supplied domain/question.
   Check the dead-end / completed-research ledger so topics aren't duplicated.
2. **Read Local Grounding First:**
   - Read the repo's `AGENTS.md`, relevant `docs/`, and the specific code
     modules involved so you know existing constraints, terminology, and
     rejected approaches.
3. **Pull & Verify Sources (`search_web`):**
   - Gather 3–8 high-signal primary sources (canonical foundational papers/books
     + recent advances + concrete practitioner postmortems).
   - Cross-check authors, publication years, DOIs/arXiv IDs/URLs, and key
     assumptions/caveats of each method.
4. **Synthesize an Applied Write-Up** with this exact structure:
   - **Question & Repo Context:** exact files/systems/constraints in `<repo>`.
   - **Theory & Vetted Sources:** concise synthesis with full verified
     citations (DOI / arXiv / canonical URL + verification date).
   - **Comparison / Design Tradeoffs:** compact table comparing 2–4 approaches
     (assumptions, strengths, failure modes, fit with `<repo>`'s constraints).
   - **Concrete Hypotheses & Actionable Next Steps:** 2–4 falsifiable
     experiments, bake-off candidates, design rules, or bibliography additions
     — explicitly flagging any conflicts with existing repo invariants.
   - **Known Gaps / Unverified Leads:** note anything behind paywalls or lacking
     a primary source rather than guessing.

---

## 3. Where Outputs Go (Respecting No-Ephemeral-Docs Policy!)

**NEVER** commit ad-hoc `docs/design-*.md`, `docs/*-proposal.md`, or
`docs/investigations/*` files into a repo's VCS (blocked by
`04-ephemeral-docs.sh`). Choose the output sink according to the repo's
conventions:

1. **GitHub Issue (`gh issue create` / `gh issue comment`)** — **Default for
   repo-bound research pulls.** Create or append to a labeled `research` issue
   in the target repo (keeps full provenance trail, searchable, zero VCS
   clutter). For `chymera`, this also establishes the required `#N` provenance
   trail before promoting verified citations into `docs/bibliography.md`.
2. **Durable Bibliography / Methodology Doc Update (`pr-ready`)** — Only when
   the repo has a designated durable reference doc explicitly meant to grow
   (e.g., `chymera/docs/bibliography.md` after issue provenance,
   `polity/docs/methodology-guide.md`) and the user opted into repo edits.
3. **Local Research Archive (`~/.cache/standing-tasks/research/<domain>/<slug>.md`)** —
   Default when running offline, cross-repo (`global/theory-research-pull`), or
   in read-only mode (no GitHub writes without user consent).

## 4. Stopping Conditions
- `notes=N` (default: 1–3 focused, thoroughly verified write-ups per run).
- `time=Xm` or `indefinite` (working systematically through a topic queue and
  logging each completed write-up in the research index).

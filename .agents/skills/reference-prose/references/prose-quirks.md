# LLM Prose Quirks Taxonomy

A descriptive catalog of recurring stylistic, syntactic, and structural habits
in LLM-generated prose, paired with neutral reference-style rewrites.

Use judgment rather than mechanical find-and-replace. An isolated mild quirk in
an otherwise clear sentence is usually benign; clusters of these habits degrade
readability and credibility.

---

## 1. Syntactic Compression & Parse Friction

### 1.1 Zero-relativizer (`that`-deletion) causing noun-phrase collisions
Omitting the optional relative pronoun `that` or `which` in object relative
clauses—especially inside prepositional chains or dense technical noun
phrases—pushes two noun phrases together and forces the reader to backtrack
(a garden-path parse).

- **Bad:** "Replace the coverage files of the plugins the PR rebuilt."
- **Bad:** "The baseline is up to a day old for PRs a plugin doesn't touch."
- **Bad:** "The value is the one the finalization stage reports."
- **Good:** "Replace the coverage files for the plugins that the PR rebuilt."
- **Good:** "For PRs that do not modify a plugin, the baseline may be up to a day old."
- **Good:** "This value matches the one that the finalization stage reports."

*Note:* Retaining `that` is especially helpful when the embedded clause's
subject is itself a multi-word noun phrase (`an attempt [that] the retry
controller would reject`). Also check whether the clause's subject and object
are inverted relative to the natural direction of the action (PRs touch plugins,
rather than plugins touching PRs).

### 1.2 Compressed noun stacks & telegraphic ellipsis
Stacking modifiers or dropping determiners and head nouns to sound terse makes
prose harder to parse than standard English.

- **Bad:** "Name-level per-function call summary."
- **Bad:** "Can behave like Lax–Wendroff where the solution is smooth and like upwind at a jump."
- **Good:** "Summary of calls and references made by a function."
- **Good:** "Can behave like the Lax–Wendroff scheme in smooth regions and like the upwind scheme near discontinuities."

### 1.3 Indirect negative comparisons & vague pronoun substitutes
Double-negative comparisons paired with `one` as a noun substitute slow down
comprehension.

- **Bad:** "Explicit diffusion is viable where the diffusive limit is no tighter than the advective one."
- **Good:** "Explicit diffusion is viable when the advective time-step limit is already at least as restrictive as the diffusive limit."

### 1.4 Overpacked sentences without breathing room
Cramming multiple options, parenthetical caveats, and conditions into one dense
sentence obscures the structure.

- **Bad:** "Diffusion terms are usually treated implicitly, with Crank–Nicolson (often with a backward-Euler start), backward Euler when robustness matters more than accuracy, or BDF2."
- **Good:** Split into two sentences or a short bulleted list when three or more methods each carry their own qualifier.

---

## 2. "Punchy Explainer" Habits (Tier 2)

Models frequently fall into this register when instructed to write "plain
English, short sentences, active voice, no hype."

### 2.1 Choppy micro-sentence cadence ("too-short stairs")
Chaining stubby 3–7 word sentences creates a halting rhythm—like climbing
stairs whose steps are too short to stride naturally yet too spaced to take two
at a time.

- **Bad:** "Pick a cell. Its equation is not satisfied by the current guess. Change its pressure so its equation holds. Then move to the next cell."
- **Good:** "In each iteration, the solver visits each cell and updates its pressure so that the cell's discrete equation is satisfied given the current neighbor values."

### 2.2 Forced imperative roleplay & hyperbolic openers
Opening with empty superlatives or pretending the reader is manually executing
an algorithm—often introducing factual inaccuracy just to keep the imperative
snappy.

- **Bad:** "Here is the simplest idea there is. Pick a cell. Its equation is not satisfied..." *(Overclaims that every cell is unsatisfied; attributes the method to historical engineers only afterward.)*
- **Bad:** "Read the theorem as a map of the exits."
- **Good:** State the method directly (or as numbered algorithmic steps) and state what the theorem restricts without imperative stage directions.

### 2.3 Invented metaphors & callbacks
Ad-hoc metaphors can confuse non-expert readers into wondering whether the
borrowed word is established domain terminology, especially when called back
later in the paragraph.

- **Bad:** "Read the theorem as a map of the exits. ... Every modern shock-capturing scheme takes this exit."
- **Good:** "The theorem applies only to linear schemes. Allowing the scheme's weights to depend on the solution bypasses this restriction and forms the basis of modern shock-capturing methods."

### 2.4 Antithesis / negative parallelism ("not X, Y") & smug epigrams
Framing routine statements as dramatic rejections of an assumption nobody held,
or closing a point with an aphoristic quip.

- **Bad:** "In an incompressible fluid, pressure is a constraint, not a state." *(Acceptable once if contrasting two explicit models; grating when repeated as a tic.)*
- **Bad:** "At 1 × 1 the noise is exactly zero, and so is the information."
- **Good:** "In an incompressible fluid, pressure acts as a Lagrange multiplier enforcing the divergence constraint rather than as a thermodynamic state variable."
- **Good:** "Averaging over the entire domain eliminates statistical noise, but also removes all spatial variation."

### 2.5 Hammy understatement, colon reveals, & coy cliffhangers
Staging factual consequences as theatrical reveals or teasing the next section.

- **Bad:** "That is a nonlinear scheme even for a linear equation, and the theorem says nothing about it."
- **Bad:** "Machines do it in a fixed order, and the order turns out to matter."
- **Bad:** "It looks harmless. Run it."
- **Good:** "Because the weights depend on the data, the resulting scheme is nonlinear even when applied to a linear PDE, so the theorem does not restrict it."
- **Good:** "Machine implementations sweep the grid in a fixed order, which affects the convergence rate."

### 2.6 Manufactured reader objections & structural misplacement
Inventing a rhetorical Q&A for a doubt the reader does not hold, or placing
basic motivation and definitions late in a text as an abrupt aside.

- **Bad:** *(Mid-chapter, after stability has already been established as essential)* "Why should stability matter if your initial data are smooth and contain no short waves? Because they will."
- **Bad:** "It is about *linear* schemes, whose weights are fixed in advance." *(Slipping a prerequisite definition into a late non-restrictive clause.)*
- **Good:** Move motivating causes and prerequisites to the start of the section or chapter; state mechanisms declaratively ("Even with smooth initial data, rounding error introduces high-frequency components that an unstable scheme amplifies.").

### 2.7 Meta-signposting & rule-of-three scaffolding
Announcing the number of upcoming points before stating them, or forcing
examples and adjectives into artificial triads.

- **Bad:** "Two facts hidden in (7.2) drive the rest of the chapter. First, ... Second, ..."
- **Bad:** "It blows up, it smears, or it ripples."
- **Good:** State the properties directly without meta-commentary about how many there are or how they "drive the chapter."

### 2.8 Anthropomorphism & folksy phrasing
Attributing agency, speech, or forgiveness to code, math, or physical laws.

- **Bad:** "A diffusion problem forgives errors in its shortest waves."
- **Bad:** "The right-hand neighbor is downstream: it has no say."
- **Good:** "Diffusion damps high-frequency errors."
- **Good:** "Because information propagates from upstream, the downstream neighbor does not enter the exact solution."

*Calibration note:* Mild conventional metaphors (such as "explicit diffusion
survives at high Péclet numbers") are low-severity when isolated; prioritize
fixing anthropomorphism when it obscures mechanism or feels cutesy.

---

## 3. Corporate & Encyclopedic-Slop Habits (Tier 1)

Adapted from English Wikipedia's *Signs of AI writing* (`WP:AISIGNS`).

### 3.1 Inflated significance & puffery
Exaggerating routine mechanisms or features as historic, transformative, or
philosophically weighty (*pivotal, landmark, testament, beacon, paradigm shift,
underscores the importance of*).
- **Fix:** Replace significance claims with concrete mechanism, scope, or measured impact.

### 3.2 Copula avoidance
Substituting press-release verbs (*serves as, stands as, represents, boasts,
features, marks*) for plain *is* or *has*.
- **Bad:** "This module serves as the central registry for compiled extensions."
- **Good:** "This module is the registry for compiled extensions."

### 3.3 Trailing `-ing` superficial analysis clauses
Appending a present-participle clause that offers vague evaluative commentary
without adding facts (*"...reducing latency, thereby highlighting the system's
focus on responsiveness"*).
- **Fix:** Delete the trailing clause, or replace it with a concrete, verifiable effect.

### 3.4 AI-cluster vocabulary
Heavy clustering of words like *delve, tapestry, intricate, landscape, realm,
foster, navigate, robust, seamless, leverage, holistic, multifaceted*.
- **Fix:** Use specific, ordinary verbs and nouns (*examine, structure, build, use, handle*).

### 3.5 Didactic throat-clearing & chatbot artifacts
Patronizing signposts (*"It is important to note that..."*, *"It is worth
remembering..."*), unsolicited disclaimers, or leftover conversational framing.
- **Fix:** Delete the lead-in and start directly with the fact.

### 3.6 Theatrical formatting
Bold-leading every bullet item regardless of hierarchy, stacking em-dashes
where commas or parentheses belong, or writing cutesy colon-punchline headings
(*"Advection: the hardest easy equation"*, *"Higher order, and its price"*).
- **Fix:** Use plain descriptive headings (*"Linear advection"*, *"Higher-order
schemes"*) and reserve bolding and em-dashes for genuine structural emphasis.

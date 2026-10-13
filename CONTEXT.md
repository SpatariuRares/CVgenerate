# CVgenerate

A generator that turns one person's career, written as a JSON file (optionally from a vault of notes), into tailored CV PDFs for specific job ads.

## Language

### The career

**Vault**:
An optional Obsidian vault in `brain/` that is the source of truth about the career; the content files are written from it.
_Avoid_: brain (as a concept), knowledge base, notes folder

**Evidence**:
An Achievement or Project note that proves a Skill; a Skill with none is a claim on nothing.
_Avoid_: proof, reference

**Metric**:
A figure the career can stand behind, recorded with its source in the vault's metrics table; no other figure may appear in a CV.
_Avoid_: number, stat, KPI

**Golden rules**:
The rules in the vault's `Home.md` that every CV must satisfy: every figure is a Metric, every skill has an Evidence, an inconsistency is resolved rather than chosen.

### The CV

**Profile**:
One CV tailored for one application or role, named by its tag (`ACME`, `FE`); the untagged one is **base**.
_Avoid_: version, variant (for this meaning)

**Content file**:
The master CV of a Profile, in English, `assets/content_<TAG>.json`.

**Mirror**:
A full copy of a Profile's CV in another language, rendered as written; drafted by machine translation at most once, then owned by a human.
_Avoid_: translation, translation cache

**Pair**:
A Profile's content file and one of its Mirrors, which always change together.

**Dead field**:
A value in a Mirror for a field that is never mirrored, so no PDF ever shows it.

**Layout**:
One of the two ways a CV is drawn: **designed** (two columns, photo, one page) or **ATS** (one column, plain text, flows onto further pages).
_Avoid_: template, style, renderer (for the concept)

**Variant**:
One language in one Layout; each Variant is one PDF.

**Fit**:
Whether a rendered Variant kept all its content and how much room is left; a designed Variant whose content ran past the page is **clipped**.
_Avoid_: overflow (for the verdict), warning

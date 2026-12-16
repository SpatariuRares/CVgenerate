"""PostToolUse check: golden rule 2, the moment a vault note is edited.

`check_json_pair.py` covers the generated side of the repo - a content JSON and
its Italian mirror. Nothing covered the side the generated files are made from.
`check_evidence.py` (golden rules 2 and 3 - every skill has an evidence, every
wikilink resolves) ran only from `scripts/build.sh`'s neighbours, the
`controlla-vault` skill, or by hand, which in practice means: after the PDF had
already been built, and sometimes after it had been attached.

The mistakes it catches are the ones the vault makes when it is edited quickly:

  · a `[[wikilink]]` to a note that was renamed or never written
  · a new `brain/Skills/` note linking no achievement and no project - a skill
    claimed on nothing, which rule 2 forbids and rule 3 lets you track instead
  · a skill string in a CV that no note, alias or line of `Skills/_Indice.md`
    knows about

Unlike the JSON pair, a note cannot be checked on its own: `check_evidence.py`
takes no path, because rule 2 is a property of the whole graph - an evidence
lives in a different note from the skill that claims it. So the whole vault is
checked and the *verdict* is scoped instead: a problem about the note that was
just edited - matched by path, never by a substring of its name - exits 2 and
stops the agent, while a pre-existing problem elsewhere
is printed as a reminder and lets the call through. Editing one skill note must
not turn into a report about an unrelated one - that is how a check stops being
read.

Golden rule 7 (a note shows its current state and links only parent and proof)
is checked on any vault note, not only the evidence graph, and only ever as a
reminder: `check_evidence.sediment` names what the edited note carries - a
repeated link, a link to an ad, a dated section - and the call goes through.
Rewriting a note is a decision for the `controlla-vault` skill, not for a hook.

Fails open, like its neighbour: anything unexpected here exits 0.
"""

import json
import sys
from pathlib import Path

from context import tell_claude

CODE = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(CODE), str(CODE / "scripts")]


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        import check_evidence
        from src.profile import Profile
        from src.vault import Vault
        from src.config import data_root
        root = data_root()
    except Exception:
        return 0

    raw = payload.get("tool_input", {}).get("file_path")
    if not raw:
        return 0

    vault = Vault.find(root)
    edited = Path(raw).resolve()
    if vault.relative(edited) is None:
        return 0

    notes = []
    try:
        found = check_evidence.sediment(vault, edited)
    except Exception:
        found = []
    if found:
        notes.append(f"[VAULT] Golden rule 7, {vault.relative(edited)}: {'; '.join(found)}. "
                     "Rewrite the current state in place and link only parent and proof.")

    if not vault.in_evidence_graph(edited):
        return tell_claude(notes)

    try:
        _, problems = check_evidence.audit(vault, Profile.all(root))
    except Exception as exc:
        # An unreadable run is not a verdict: say so and let the call through
        # rather than blocking on a guess.
        notes.append(f"[VAULT] check_evidence.py could not run: {exc}")
        return tell_claude(notes)
    if not problems:
        return tell_claude(notes)

    def line(problem):
        return f"  ✗ {problem.kind:<22} {problem.detail}"

    mine = [p for p in problems if p.note is not None and p.note.resolve() == edited]
    if not mine:
        notes.append(
            f"[VAULT] {edited.relative_to(root)} is fine. The vault has {len(problems)} "
            "pre-existing problem(s) elsewhere - run the `controlla-vault` skill when you "
            "want them:\n" + "\n".join(line(p) for p in problems),
        )
        return tell_claude(notes)

    print("\n\n".join(notes + ["\n".join(line(p) for p in mine)]), file=sys.stderr)
    print(
        f"\n[VAULT] Golden rule 2. A skill with no evidence either gets one, gets a "
        f"line in brain/Domande aperte.md saying it is missing - then it is tracked, "
        f"not an error - or comes out of the CV. The fix is a decision, and decisions "
        f"live in brain/, not in this hook.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())

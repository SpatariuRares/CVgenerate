"""Structural check between a content JSON and its Italian mirror.

`translations/translations_<TAG>_it.json` is not a string cache: it is a full
copy of the CV in Italian. Nothing in the pipeline notices when the two drift
apart - `generatecv.py` regenerates the mirror only when the file is missing,
so editing the content file alone produces a stale Italian PDF with no error.

Worse than stale: `CVDataMapper.from_json_dict` rebuilds `work_experience`,
`education` and `personal_projects` *entirely from the mirror*, matched by
index. A project present in the content file but absent from the mirror does
not fall back to English - it disappears from the Italian PDF.

What is compared is the set of fields the mapper actually mirrors (see
`src/mapper.py:to_json_dict`). Skill lists, `name` and `photo` are deliberately
left out: they are never translated. Wording is not compared, only shape - this
catches a bullet added, removed or split, not one reworded.
"""

import json
import sys

# Scalars mirrored one-to-one.
SCALARS = ("title", "profile_summary", "privacy_notice", "certifications")

# Lists whose length must match; their items are plain strings.
STRING_LISTS = ("soft_skills", "languages", "contacts")

# Lists of objects: length must match, and for each item these keys must exist
# on both sides. A key mapped to "list" must also have the same length.
OBJECT_LISTS = {
    "education": {"degree": "value", "school": "value", "date": "value"},
    "work_experience": {
        "role": "value", "company": "value", "date": "value", "description": "list",
    },
    # title / technologies / link are not mirrored - only the bullets are.
    "personal_projects": {"description": "list"},
}


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def check(content, mirror, problems):
    for key in SCALARS:
        if (key in content) != (key in mirror):
            problems.append(f"{key}: present on one side only")

    for key in STRING_LISTS:
        here, there = content.get(key, []), mirror.get(key, [])
        if len(here) != len(there):
            problems.append(f"{key}: {len(here)} entries in English, {len(there)} in Italian")

    # The content file only overrides the headers it cares about; the mirror
    # always carries all eleven. Extra keys in the mirror are normal.
    for key in content.get("headers", {}):
        if key not in mirror.get("headers", {}):
            problems.append(f"headers/{key}: overridden in English, missing from the Italian mirror")

    for key, fields in OBJECT_LISTS.items():
        here, there = content.get(key, []), mirror.get(key, [])
        if len(here) != len(there):
            problems.append(
                f"{key}: {len(here)} entries in English, {len(there)} in Italian - "
                f"the Italian PDF renders {len(there)}, the rest is dropped"
            )
        for index, (a, b) in enumerate(zip(here, there)):
            for field, kind in fields.items():
                if field not in a or field not in b:
                    problems.append(f"{key}[{index}]/{field}: present on one side only")
                elif kind == "list" and len(a[field]) != len(b[field]):
                    problems.append(
                        f"{key}[{index}]/{field}: {len(a[field])} bullets in English, "
                        f"{len(b[field])} in Italian"
                    )


def main(content_file, mirror_file):
    problems = []
    check(load(content_file), load(mirror_file), problems)

    if problems:
        print(f"[SHAPE] {content_file} and {mirror_file} have drifted apart:")
        for problem in problems:
            print(f"  {problem}")
        print("[SHAPE] Fix both files before generating: the Italian PDF is built "
              "from the mirror, not from the content file.")
        return 1

    print(f"[SHAPE] OK - {content_file} and {mirror_file} match.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: check_shape.py <content.json> <translation_it.json>", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))

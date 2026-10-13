"""Build the CV PDFs of one profile. `scripts/build.sh` is a thin wrapper around this.

    python generatecv.py                    # assets/content.json      -> output/base/
    python generatecv.py ACME             # assets/content_ACME.json -> output/ACME/
    python generatecv.py AI --lang en       # only the English pair
    python generatecv.py --content assets/content_FE.json --lang it --ats   # one variant
    python generatecv.py ACME --translate it    # draft a mirror to review, then build

Exits 1 when a mirror is missing or has drifted from its content file, or when
any layout clipped its content - see `src/build.py`. `--translate` is the only
thing that ever translates, and it builds nothing: see `src/translation.py`.
"""

import argparse
import sys

from src.build import LANGS, build
from src.profile import Profile


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the CV PDFs of one profile.")
    parser.add_argument("tag", nargs="?", default="",
                        help="Profile tag: ACME builds assets/content_ACME.json. "
                             "Omit it for assets/content.json")
    parser.add_argument("--content", default=None,
                        help="Content file to build from, instead of a tag")
    parser.add_argument("--lang", nargs="+", default=list(LANGS),
                        help=f"Languages to build (default: {' '.join(LANGS)})")
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument("--ats", action="store_true",
                         help="Only the single-column, parser-friendly layout")
    variant.add_argument("--designed", action="store_true",
                         help="Only the designed two-column layout")
    parser.add_argument("--photo", default=None,
                        help='Profile photo, overriding the "photo" field of the content file')
    parser.add_argument("--no-photo", action="store_true",
                        help="Build the designed layout without a photo")
    parser.add_argument("--translate", metavar="LANG", default=None,
                        help="Draft the mirror for LANG by machine translation and stop, "
                             "so it can be reviewed before the first build")
    args = parser.parse_args(argv)

    if args.content and args.tag:
        parser.error("give a tag or --content, not both")
    profile = Profile.from_content(args.content) if args.content else Profile(args.tag)
    if args.translate:
        from src.translation import draft_translated_mirror
        try:
            path = draft_translated_mirror(profile, args.translate)
        except (FileExistsError, FileNotFoundError) as exc:
            print(f"[TRANSLATE] {exc}", file=sys.stderr)
            return 1
        print(f"[TRANSLATE] Draft written to {path}. Review it by hand - it is rendered as "
              f"written - then: LANGS=\"en {args.translate}\" scripts/build.sh {args.tag}")
        return 0
    ats = (True,) if args.ats else (False,) if args.designed else (False, True)
    return build(profile, langs=args.lang, ats=ats, photo=args.photo, no_photo=args.no_photo)


if __name__ == "__main__":
    sys.exit(main())

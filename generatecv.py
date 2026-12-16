"""Build the CV PDFs of one profile. `scripts/build.sh` is a thin wrapper around this.

    python generatecv.py                    # profiles/base/content.json      -> output/base/
    python generatecv.py ACME             # profiles/ACME/content.json -> output/ACME/
    python generatecv.py AI --lang en       # only the English pair
    python generatecv.py --content profiles/FE/content.json --lang it --ats   # one variant

Exits 1 when a mirror has drifted from its content file, when the photo is
missing, or when any layout clipped its content - see `src/build.py`.
"""

import argparse
import sys

from src.build import LANGS, build
from src.profile import Profile


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the CV PDFs of one profile.")
    parser.add_argument("tag", nargs="?", default="",
                        help="Profile tag: ACME builds profiles/ACME/content.json. "
                             "Omit it for profiles/base/content.json")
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
    args = parser.parse_args(argv)

    if args.content and args.tag:
        parser.error("give a tag or --content, not both")
    profile = Profile.from_content(args.content) if args.content else Profile(args.tag)
    ats = (True,) if args.ats else (False,) if args.designed else (False, True)
    return build(profile, langs=args.lang, ats=ats, photo=args.photo, no_photo=args.no_photo)


if __name__ == "__main__":
    sys.exit(main())

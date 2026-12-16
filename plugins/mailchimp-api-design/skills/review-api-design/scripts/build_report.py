#!/usr/bin/env python3
"""Build the HTML report for an API design review.

Reads the review data, checks it, adds the local time of the build as `time`,
and writes a copy of ../assets/report-template.html with the data in its data
block. The report and the data are named for the API and the time of the
build, so that earlier reviews are kept. The fields are described in ../references/report-data.md.
Needs Python 3.8 or later and nothing else. Run with --help for usage and
exit codes.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "report-template.html"
REQUIRED = ("api", "reviewed", "source", "date", "grade", "meaning", "counts", "areas", "changes", "findings", "design")
DATA_BLOCK = re.compile(r'(<script type="application/json" id="review-data">\n)\{\}(\n</script>)')

BAD_DATA = 3
BAD_FILE = 4

EPILOG = """\
example:
  python3 build_report.py api-design-review-data.json

Writes the report beside the data file, as
api-design-review-<api-name>-<date>-<time>.html, and moves the data to a file
named to match, with the extension .json. <api-name> comes from the data's
`api` field, and the date and time are local, as YYYY-MM-DD-HHMMSS. The data
in both files gains `time`, the local time of the build, such as "14:23 EST".
No existing file is replaced. Prints the two paths as JSON: {"report": "...", "data": "..."}.

exit codes:
  0  the report was written
  2  the arguments are wrong
  3  the data isn't valid JSON, isn't an object, or lacks a required field
  4  a file can't be read or written
"""


def fail(code: int, message: str) -> None:
    print(f"build_report.py: {message}", file=sys.stderr)
    sys.exit(code)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="build_report.py",
        description="Build the HTML report for an API design review from its data.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("data", type=Path, help="JSON file that holds the review data; it is moved to a name that matches the report")
    args = parser.parse_args()

    try:
        data = json.loads(args.data.read_text(encoding="utf-8"))
    except OSError as exc:
        fail(BAD_FILE, f"can't read {args.data}: {exc.strerror}. Write the review data to that file first.")
    except json.JSONDecodeError as exc:
        fail(BAD_DATA, f"{args.data} isn't valid JSON: {exc}. Fix the file and run this again.")
    if not isinstance(data, dict):
        fail(BAD_DATA, f"{args.data} must hold one JSON object with the review data.")
    missing = [field for field in REQUIRED if field not in data]
    if missing:
        fail(BAD_DATA, f"{args.data} is missing required fields: {', '.join(missing)}. "
                       f"Required: {', '.join(REQUIRED)}.")

    now = datetime.now().astimezone()
    data["time"] = now.strftime("%H:%M %Z").strip()

    try:
        template = TEMPLATE.read_text(encoding="utf-8")
    except OSError as exc:
        fail(BAD_FILE, f"can't read the template at {TEMPLATE}: {exc.strerror}. "
                       "The skill's assets folder must sit beside its scripts folder.")
    if len(DATA_BLOCK.findall(template)) != 1:
        fail(BAD_FILE, f"{TEMPLATE} doesn't have exactly one empty data block. Reinstall the skill.")
    # Escape `<` so that no value can end the script block early.
    block = json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    report = DATA_BLOCK.sub(lambda m: m.group(1) + block + m.group(2), template)

    name = re.sub(r"[^a-z0-9]+", "-", str(data["api"]).lower()).strip("-") or "api"
    stem = f"api-design-review-{name}-{now:%Y-%m-%d-%H%M%S}"
    folder, suffix, count = args.data.parent, "", 1
    while any((folder / f"{stem}{suffix}{ext}").exists() for ext in (".html", ".json")):
        count += 1
        suffix = f"-{count}"
    target, kept = folder / f"{stem}{suffix}.html", folder / f"{stem}{suffix}.json"
    try:
        target.write_text(report, encoding="utf-8")
        kept.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        args.data.unlink()
    except OSError as exc:
        fail(BAD_FILE, f"can't write the report in {folder}: {exc.strerror}.")
    print(json.dumps({"report": str(target), "data": str(kept)}))


if __name__ == "__main__":
    main()

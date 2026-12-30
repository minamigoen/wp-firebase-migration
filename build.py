"""Create an isolated Firebase Hosting example. Never deploy."""
import argparse
import csv
import json
import re
from pathlib import Path

FIELDS = ["source", "target", "kind"]
KINDS = {"revised", "archive"}


def valid(path):
    if not path or not re.fullmatch(r"/[a-zA-Z0-9_./-]+", path):
        return False
    return all(x not in ("", ".", "..") for x in path[1:].removesuffix("/").split("/"))


def plan(file, public, permanent=False):
    with Path(file).open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != FIELDS:
            raise ValueError("expected source,target,kind")
        items = list(rows)
    if not items:
        raise ValueError("empty input")
    rules, seen = [], set()
    root = Path(public).resolve(strict=True)
    for line, row in enumerate(items, 2):
        src, dst, kind = (row[k] for k in FIELDS)
        if None in row or kind not in KINDS or not valid(src) or not valid(dst):
            raise ValueError(f"row {line}: invalid fields or path")
        if src in seen:
            raise ValueError(f"row {line}: duplicate source")
        seen.add(src)
        if not dst.endswith("/"):
            raise ValueError(f"row {line}: target must end in /")
        page = (root / dst[1:] / "index.html").resolve()
        if not page.is_relative_to(root) or not page.is_file() or not page.stat().st_size:
            raise ValueError(f"row {line}: missing or empty target")
        rules.append(dict(source=src, destination=dst, type=301 if permanent else 302))
    if seen.intersection(r["destination"] for r in rules):
        raise ValueError("chain or cycle: link directly to final pages")
    return rules


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="routes.csv")
    parser.add_argument("--public", default="public")
    parser.add_argument("--permanent", action="store_true")
    parser.add_argument("--out", default="redirects.generated.json")
    args = parser.parse_args()
    rules = plan(args.csv, args.public, args.permanent)
    target = Path(args.out)
    if not target.name.endswith(".generated.json") or target.is_symlink():
        parser.error("choose a new *.generated.json file")
    with target.open("x", encoding="utf-8") as f:
        json.dump({"hosting": {"redirects": rules}}, f, indent=2)
    print(f"{len(rules)} rules -> {target}")


if __name__ == "__main__":
    main()
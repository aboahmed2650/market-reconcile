"""Compare gate charges with receipts using exact, whole currency units."""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def read_ledger(path, amount_field):
    """Keep every occurrence of a ticket so duplicate rows cannot overwrite one another."""
    amounts = defaultdict(list)
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        if next(reader, None) != ["ticket_id", amount_field]:
            raise ValueError(f"{path}: expected header ticket_id,{amount_field}")
        for row in reader:
            if not row:
                continue
            if len(row) != 2 or not row[0].strip():
                raise ValueError(f"{path}:{reader.line_num}: expected a ticket ID and amount")
            ticket, value = (cell.strip() for cell in row)
            if not re.fullmatch(r"[0-9]{1,15}", value):
                raise ValueError(f"{path}:{reader.line_num}: invalid {amount_field} amount")
            amounts[ticket].append(int(value))
    return dict(amounts)


def reconcile(charges, receipts):
    """Compare by ticket, excluding ambiguous and unpaired rows from the signed gap."""
    counts = Counter()
    issues = []
    paired_gap = 0
    for ticket in sorted(charges.keys() | receipts.keys()):
        due = charges.get(ticket, [])
        paid = receipts.get(ticket, [])
        if len(due) > 1 or len(paid) > 1:
            status = "duplicate"
        elif not due:
            status = "receipt_only"
        elif not paid:
            status = "missing_receipt"
        else:
            gap = due[0] - paid[0]
            paired_gap += gap
            status = "match" if gap == 0 else "amount_mismatch"
        counts[status] += 1
        if status != "match":
            issues.append(dict(ticket_id=ticket, status=status, expected=due, paid=paid))
    return {
        "tickets": sum(counts.values()),
        "matches": counts["match"],
        "review": len(issues),
        "paired_gap": paired_gap,
        "issues": issues,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("crossings", type=Path)
    parser.add_argument("receipts", type=Path)
    parser.add_argument("--json", action="store_true", help="emit structured output")
    args = parser.parse_args(argv)
    try:
        report = reconcile(read_ledger(args.crossings, "expected"),
                           read_ledger(args.receipts, "paid"))
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("{tickets} tickets | {matches} matched | {review} for review".format(**report))
        print("Paired gap (expected minus paid):", report["paired_gap"])
        for issue in report["issues"]:
            print("{ticket_id!r}: {status}  expected={expected}  paid={paid}".format(**issue))
    return int(report["review"] > 0)


if __name__ == "__main__":
    sys.exit(main())

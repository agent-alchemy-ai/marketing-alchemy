"""A-3.1: a test sign-up reached the Kit form.

  python3 tools/marketing/kit_check.py --since 1h
"""
import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="1h", help="e.g. 1h or 30m")
    a = ap.parse_args(argv)
    n, unit = int(a.since[:-1]), a.since[-1]
    delta = dt.timedelta(hours=n) if unit == "h" else dt.timedelta(minutes=n)
    now = dt.datetime.now(dt.timezone.utc)
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    from sources import KitClient
    count = KitClient().count_form_subscribers((now - delta).strftime(fmt), now.strftime(fmt))
    print(f"new subscribers on the form in the last {a.since}: {count}")
    return 0 if count >= 1 else 1


if __name__ == "__main__":
    sys.exit(main())

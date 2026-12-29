"""Explicit retention cleanup. Run with --dry-run before applying."""
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil
import os
from .store import audit, database, initialize


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, required=True)
    parser.add_argument("--apply", action="store_true", help="Permanently delete matching records and files")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be at least 1")
    root = Path(os.environ.get("DATA_DIR", "/data"))
    initialize(root)
    cutoff = (datetime.now(timezone.utc) - timedelta(days=args.days)).isoformat(timespec="seconds")
    with database(root) as db:
        ids = [r[0] for r in db.execute("SELECT id FROM projects WHERE created_at < ?", (cutoff,))]
        if args.apply:
            for pid in ids:
                db.execute("DELETE FROM projects WHERE id=?", (pid,))
                audit(db, "retention", "delete", pid)
    if args.apply:
        for pid in ids:
            shutil.rmtree(root / "projects" / pid, ignore_errors=True)
    print(("Deleted " if args.apply else "Would delete ") + str(len(ids)) + " projects")


if __name__ == "__main__":
    main()

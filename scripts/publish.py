#!/usr/bin/env python3
"""Publish at most one queued story per date (Asia/Kolkata). Idempotent:
rerunning for a date that already has a published story changes nothing."""
import argparse, json, shutil, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).parent))
from build import ROOT, build, validate
from editorial import errors

def load(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None, help="YYYY-MM-DD (default: today Asia/Kolkata)")
    args = ap.parse_args()
    date = args.date or datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d")
    reg_path = ROOT/"content/published.json"
    registry = load(reg_path, [])
    if any(e["date"] == date for e in registry):
        print(f"already published for {date}; no duplicate created"); build(); return 0
    published_ids = {e["id"] for e in registry}
    published_keys = set()
    for e in registry:
        p = ROOT/"content/stories"/f"{e['id']}.json"
        if p.exists(): published_keys.add(json.loads(p.read_text(encoding="utf-8"))["example_key"])
    queue = sorted((ROOT/"content/queue").glob("*.json"))
    if not queue:
        print("queue empty; nothing published"); build(); return 0
    log_path = ROOT/"content/publish-log.json"; log = load(log_path, [])
    for q in queue:
        story = json.loads(q.read_text(encoding="utf-8"))
        if story.get("trend", {}).get("date_ist") != date:
            continue
        errs = validate(story, published_ids, published_keys) + errors(story, date)
        if any(e["slug"] == story.get("slug") for e in registry):
            errs.append("duplicate story URL")
        if errs:
            rej = ROOT/"content/rejected"; rej.mkdir(exist_ok=True)
            shutil.move(str(q), rej/q.name)
            log.append({"date": date, "id": story.get("id"), "action": "skipped", "reason": "; ".join(errs)})
            log_path.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"skipped {story.get('id')}: {'; '.join(errs)}"); continue
        dest = ROOT/"content/stories"/f"{story['id']}.json"
        shutil.move(str(q), dest)
        registry.append({"id": story["id"], "slug": story["slug"], "date": date})
        reg_path.write_text(json.dumps(registry, ensure_ascii=False, indent=1), encoding="utf-8")
        log.append({"date": date, "id": story["id"], "action": "published"})
        log_path.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"published {story['id']} for {date}")
        build(); return 0
    # Legacy queue fallback: stories queued before the trend-evidence contract
    # (no trend/article fields) still publish on schedule, oldest first, after
    # the same validate() checks. Trend-dated stories above keep priority.
    for q in queue:
        if not q.exists():
            continue
        story = json.loads(q.read_text(encoding="utf-8"))
        if story.get("trend"):
            continue
        errs = validate(story, published_ids, published_keys)
        if any(e["slug"] == story.get("slug") for e in registry):
            errs.append("duplicate story URL")
        if errs:
            print(f"legacy queue story {story.get('id')} not publishable: {'; '.join(errs)}")
            continue
        dest = ROOT/"content/stories"/f"{story['id']}.json"
        shutil.move(str(q), dest)
        registry.append({"id": story["id"], "slug": story["slug"], "date": date})
        reg_path.write_text(json.dumps(registry, ensure_ascii=False, indent=1), encoding="utf-8")
        log.append({"date": date, "id": story["id"], "action": "published", "route": "legacy-queue"})
        log_path.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"published {story['id']} for {date} (legacy queue)")
        build(); return 0
    print("no valid story in queue; nothing published"); build(); return 0

if __name__ == "__main__":
    raise SystemExit(main())

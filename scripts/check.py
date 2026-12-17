#!/usr/bin/env python3
"""Pre-publish checks for every published + queued story. Exit 1 on any error."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from build import ROOT, SCENES, validate

def main():
    files = sorted((ROOT / "content/stories").glob("*.json")) + \
        sorted((ROOT / "content/queue").glob("*.json"))
    seen_keys, seen_ids, bad = {}, {}, 0
    for f in files:
        s = json.loads(f.read_text(encoding="utf-8"))
        errs = validate(s)
        for p in s.get("pages", []):
            if p.get("scene") not in SCENES:
                errs.append(f"scene not in generator: {p.get('scene')}")
        if s.get("example_key") in seen_keys:
            errs.append(f"duplicate example_key with {seen_keys[s['example_key']]}")
        seen_keys[s.get("example_key")] = s.get("id")
        if s.get("id") in seen_ids:
            errs.append(f"duplicate id with {seen_ids[s['id']]}")
        seen_ids[s.get("id")] = f.name
        if not s.get("references"):
            errs.append("missing references (fact/visual/decision)")
        status = "OK " if not errs else "FAIL"
        if errs: bad += 1
        print(f"{status} {s.get('id')} pages={len(s.get('pages', []))} "
              f"captions={[len(p.get('heading','')) + len(p.get('body','')) for p in s.get('pages', [])]}"
              + (f" :: {'; '.join(errs)}" if errs else ""))
    # Photo-visibility guard: template="vertical" collapsed the photo area
    # to zero height in the AMP player (the text panel covered the whole
    # page, so no photo showed). Every generated story page must use the
    # fill + flex-column layout with one photo per page, or stop.
    site_stories = ROOT / "site" / "stories"
    if site_stories.exists():
        for story_file in sorted(site_stories.glob("*/index.html")):
            html = story_file.read_text(encoding="utf-8")
            pages = html.count("<amp-story-page id=")  # not page-outlink
            if ('template="vertical"' in html or pages == 0
                    or html.count('class="page-inner"') != pages
                    or html.count('class="scene-wrap"') != pages
                    or html.count("<amp-img") < pages):
                print(f"FAIL photo layout in {story_file}: pages={pages}")
                bad += 1
    print(f"checked {len(files)} stories, {bad} failing")
    return 1 if bad else 0

if __name__ == "__main__":
    raise SystemExit(main())

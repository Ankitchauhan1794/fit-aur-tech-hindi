# Fit Aur Tech Hindi — status
- 2026-12-11: Project started (fitness + computer science). Hindi Maths Stories repo was empty, nothing published; Ankit authorized deleting that repo only.
- Local ready: 1 story published in registry for 2026-12-11 (long jump run-up), 6 queued (RAM/storage, warm-up, cache, workout log, DNS, long jump prep) = daily through 2026-12-17.
- AMP validator: PASS for story 1. Idempotent rerun, empty queue, bad draft tests: pass locally.
- Automation: GitHub Actions cron 13:30 UTC = 19:00 IST, publish 1/day, commit back, deploy GitHub Pages.
- Queue refill: no free authorized scheduled AI access found; Muse can refill weekly when Ankit asks / via scheduled Muse job if he approves. Queue runs out after 2026-12-17 publication.
- Pending: repo creation + Pages source (browser), push, live check, Search Console verify+sitemap, AdSense check in his account.
- Spend: Rs 0.

## Redesign v2 (2026-12-11 night, local only — NOT pushed yet)
- Shared generator (scripts/build.py): every page = own PIL scene image (720x800, no burned-in text/labels; thin arrow only on takeoff-board scene) on top, solid dark panel (#14202b) below with Hindi heading + caption in HTML. Big English boxes removed and validator now rejects 'big', missing scene, caption >280 chars. Panel padded 52px top (player controls) / 52px bottom.
- Poster: 960x1280 (3:4) cover-scene art, no burned-in title. Logo 512 kept.
- Long jump retitled "लॉन्ग जंप का रन-अप कहाँ से शुरू करें?"; scenes cover/speed/rhythm/board/mark/practice; rhythm heading "अपने कदमों की लय पहचानो।", board heading "पैर कहाँ पड़ा?"; beginners 10–14 strides, controlled speed, flat foot, foul line.
- RAM retitled "8 GB RAM और 128 GB स्टोरेज में फर्क क्या है?"; scenes phone-numbers/gallery/editor/summary/question/answer; question page then answer on next tap.
- Other queued stories got clean no-text diagram scenes (warmup/cache/log/dns/prep).
- References recorded per story JSON ("references": fact link, visual link, decision per page for stories 1–2): World Athletics https://worldathletics.org/disciplines/jumps/long-jump ; IAAF Run-Jump-Throw PDF p.113 (visual only, own artwork); Android Help https://support.google.com/android/answer/7431795?hl=en-IN . Layout/best-practice guides given by Ankit: amp.dev amp_story_layouts, Google web-stories creation best practices.
- Validation: build OK (1 published; --preview-all renders all 7 to /tmp, registry/queue untouched); amphtml-validator PASS for long-jump and RAM story pages; caption lengths 86–153 chars all stories.
- Screenshots: preview/ has 360x800 + 390x844 mock-layout screenshots (longjump pages 1/3/4, RAM page 1) — Hindi fully readable, no cut-off. NOTE: real AMP player screenshot failed locally because headless shell cannot reach cdn.ampproject.org (runtime never loaded, pages stacked); mock replicates exact CSS sizes. Real-device/player check still pending after push.
- Remains: push redesign (build.py + content JSONs + STATUS + .gitignore; NOT preview/ or site/), verify live story pages in real browser/phone, manual workflow_dispatch idempotency test, first scheduled 19:00 IST run, Search Console verify+sitemap, AdSense account check.

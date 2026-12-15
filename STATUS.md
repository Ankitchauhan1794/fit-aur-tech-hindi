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

## v3 editorial spec run (2026-12-11 night, local only — NOT pushed)
- EDITORIAL_GUIDE.md added (read guide + last STATUS run note at each run start). Defect log inside:
  v1 p3 burned-in RHYTHM/labels/arrows + HTML caption over it; white caption invisible on cream;
  fill-layer crop cut text edges. Honest basis: v1 generator behaviour, no local git history.
- Long jump now EXACT 5 pages, title "लॉन्ग जंप में दौड़ कहाँ से शुरू करें?", same runway/direction:
  cover (shoe+start tape+runway, heading only) / two-places (top-down, HTML label chips, thin arrow) /
  rhythm (3 footprints) / board (side view, thin arrow) / sequence (3 frames). No stride-count claim.
- RAM now EXACT 6 pages, same phone + blue bicycle photo: phone+8/128 chips / gallery saved /
  editor crop-handles+sliders / saved cropped in gallery / restart question / answer storage.
  Gallery vs editor visually distinct (checked screenshots).
- Repeated tap strip removed from template. Labels are HTML chips, never burned into scenes.
- Reference sheets: content/references/01-long-jump.md, 02-ram.md (page|claim|source|show|own-licence).
  Queued 03-07 keep references field (fact/visual/decision).
- scripts/check.py added + wired into .github/workflows/publish.yml before publish (workflow file
  cannot be pushed via connector - parent via browser). Local check: 7 stories OK, 0 failing.
- AMP validator PASS long-jump + RAM. Captions 37-84 chars (LJ), 44-75 (RAM).
- Screenshots (mock exact CSS; real AMP CDN unreachable in headless shell - real player check pending):
  preview/v3-longjump-{360x800,390x844}-page1..5.png, preview/v3-ram-390x844-page1..6.png,
  preview/rhythm-before-after.png (left = reconstruction of v1 defect, right = v3 page 3).
  Visually inspected: Hindi readable, matras intact, labels clear, no edge cut-off.
- Queue truly ready: 6 queued (02 RAM 12 Dec ... 07 prep 17 Dec) + 1 published; check.py passes all.
  Refill after 17 Dec depends on Ankit asking Muse / approving scheduled refill (no free scheduled AI).
- Automation local tests: check.py pass; earlier idempotent/empty/bad-draft tests pass (v2 note).
  First scheduled 19:00 IST run + manual dispatch idempotency: pending live.
- Blockers: Cloudflare not signed in (no Cloudflare preview link); Search Console verify+sitemap
  pending; AdSense account/approval pending; real phone/AMP-player check pending after push. Spend Rs 0.

## v4 AI photos preview (2026-12-11 night, local only — NOT pushed, NOT live)
- Photos AI-generated by parent prompt, copied (originals kept) to
  assets-src/longjump-cover.webp + assets-src/longjump-rhythm.webp.
  Cover: shoe + yellow check mark level with shoe + runway ahead, no text.
  Rhythm: 3 stacked side-view panels, foot contact in each. No publisher photo.
- Generator: photo scenes photo-cover/photo-rhythm; build crops/resizes to
  site/assets/<slug>/page-N.jpg (720 wide, jpg q82; cover 720x1152, rhythm 720x1120).
  Poster from cover photo, 960x1280 3:4, poster.jpg q82, no burned text.
  Top empty strip removed (.page padding 0, image full-bleed top); no tap strip (verified 0).
- Long jump title/cover heading EXACT "लॉन्ग जंप का रन-अप कहाँ से शुरू करें?", cover title only,
  no paragraph, no 10-14 advice anywhere in story. Rhythm heading "अपने कदमों की लय पहचानो",
  caption EXACT "एक ही निशान से दो बार दौड़कर देखो। क्या दोनों बार कदमों की लय एक जैसी थी?"
- check.py: 7 stories OK. AMP validator long-jump: PASS. Preview-all build: preview/site-v4.
- Screenshots 360x800 (mock exact CSS; real AMP CDN unreachable in headless shell,
  real player check pending): preview/v4-cover-360x800.png, preview/v4-rhythm-360x800.png.
  Visually inspected: yellow mark clear at small size, 3 steps clear, title in panel
  below image (does not cover shoe/mark), white Hindi on dark panel readable.
- BINARY NOTE: assets-src/*.webp are binary; push_files (UTF-8 only) cannot push them.
  Parent must upload via browser (or other route) before/with code push, else build fails
  on missing photo (validate() now errors if photo file absent). No base64 done.

## v5 cover label + rhythm steps preview (2026-12-11 night, local only — NOT pushed, NOT live)
- Cover photo kept. HTML chip "शुरुआती निशान" (.chip-marker, top 56% right 15%, pointer
  to marker) left/above yellow marker; visually verified: does not cover shoe or marker,
  title only in panel below.
- Rhythm: video generation unavailable in user's region (not retried). Fallback = 3 AI
  step moments copied to assets-src/rhythm-step-1.webp / rhythm-step-2.webp (flight) /
  rhythm-step-3.webp (originals kept). Generator scene photo-rhythm-steps composites
  720x1240 stacked panels, crop top=70 keeps BOTH shoes fully visible in every panel
  (visually verified), foot positions clearly change (contact -> flight -> contact).
  Heading/caption exact as before, caption in dark panel below, covers no shoes.
- check.py: 7 stories OK. AMP validator long-jump: PASS. Preview build: preview/site-v5.
- Screenshots 360x800 (mock exact CSS; real AMP player check pending):
  preview/v5-cover-360x800.png, preview/v5-rhythm-360x800.png.
- BINARY NOTE: rhythm-step-*.webp also binary; parent browser-upload route needed for
  preview branch, same as cover/rhythm webp. Spend Rs 0.

## v5 RAM preview + weekly method (2026-12-11 night, local only — NOT pushed, NOT live)
- RAM preview build: preview/site-v5 (7 stories). Screenshots 360x800 mock exact CSS
  (real AMP player check pending): preview/v5-ram-page1..6-360x800.png +
  preview/v5-ram-contact-sheet.png. Inspected: same phone + same blue bicycle photo
  pages 2/3/4/6, gallery (grid) vs editor (dark, crop handles+sliders) distinct,
  captions in dark panel below, cover no subject, Hindi readable, matras intact.
- DEFECT FOUND+FIXED page 4 (bicycle-saved): zoom=1.45 made wheels overflow photo
  frame and phone screen. Fix in scripts/build.py: render big, centre-crop, paste
  contained in frame; green frame + saved tick. Rebuilt + re-screenshotted, verified.
- check.py: 7 stories OK, 0 failing. AMP validator RAM: PASS
  (npx amphtml-validator preview/site-v5/stories/phone-ram-vs-storage/index.html).
- EDITORIAL_GUIDE.md section 9: weekly topic-selection method (1 fitness + 1 tech
  question/week, 2 related posts each with link/date/views/likes; growth claim only
  after views on two dates, single total = "अब तक के views"; own-site cover-open vs
  last-page, page-level drop-off or unavailable; one-change experiment, first =
  short run-up clip instead of 3 stills, low data = result open).
- content/weekly-log.md template added (no invented numbers).
- content/references/02-ram.md: Branch Education technique refs recorded
  (7J7X7aZvMXQ memory/DRAM vs SSD, TfhL5kBiQVI cache hierarchy) — method only,
  own screens/visuals, nothing copied.
- content/references/01-long-jump.md: fitness video refs gEfSH6u2wrA / WkpPl29jDI4
  placeholder, browser check pending, nothing invented.
- Spend Rs 0.

## Fitness references recorded (2026-12-11 night, local only — NOT pushed)
- content/references/01-long-jump.md: placeholder replaced with V1/V2 findings
  (own words, nothing copied). V1 gEfSH6u2wrA Jumpers University 16 Apr 2024,
  views 59,115 + likes 1,008 on 2026-12-11: provisional cone, toes behind mark,
  no steering strides to board, count takeoff-foot contacts, consistent cluster
  over ~5 runs, measure back from board; step count by age/skill/speed, most ~12
  (not a fixed rule, not added to story). V2 WkpPl29jDI4 Outperform 20 Jan 2018,
  views 375,936 + likes 4,149 on 2026-12-11: first 3-5 steps consistent prep
  routine, know starting foot before push-off, controlled acceleration.
- Alignment: cover "शुरुआती निशान" label + rhythm caption (two runs, same mark,
  rhythm same?) match V1 repeatability. Starting-foot consistency = candidate
  next fitness story. Current story text unchanged (needs Ankit approval).
- content/weekly-log.md: first entry 2026-12-11, views labelled "अब तक के views"
  (single date, NO growth claim), own-site page data unavailable, first
  experiment = short run-up clip instead of 3 stills, result open.
- Spend Rs 0.

## v6 RAM AI images (2026-12-12, local preview only — NOT pushed, NOT live)
- User rejected drawn RAM version ("ram story is not good"); replaced all drawn
  scenes with AI-generated images, no text in images, Hindi headings/captions
  unchanged in dark panel below image.
- assets-src/ram-cover.webp (p1, desk vs shelves in phone, 8/128 HTML chips),
  ram-gallery.webp (p2 + p6 answer reuse), ram-editor.webp (p3, crop frame +
  sliders), ram-saved.webp (p4 + p5 restart question reuse — chosen over gallery
  for variety; green tick visible on p5). Originals kept as media-generation-ram-*.
- Generator: photo-ram-* scenes in PHOTOS (720x1120 crops, whole phone kept);
  poster 960x1280 from cover photo, no burned text.
- check.py: 7 stories OK, 0 failing. AMP validator RAM: PASS
  (preview/site-v6/stories/phone-ram-vs-storage/index.html).
- Screenshots 360x800 mock exact CSS (real AMP player pending):
  preview/v6-ram-page1..6-360x800.png + preview/v6-ram-contact-sheet.png.
  Inspected: phone/bicycle whole on every page, captions below not covering
  subject, gallery vs editor distinct, Hindi readable.
- Binary webp assets need browser-upload route before any branch push
  (push_files is UTF-8 only), same as long-jump photos.
- Spend Rs 0.

## v7 RAM ChatGPT images (2026-12-12, local preview only — NOT pushed, NOT live)
- User rejected v6 Muse-tool images too ("not looking good, use ChatGPT with
  detailed prompt"). assets-src/ram-cover/gallery/editor/saved.webp replaced
  with ChatGPT-generated images, all from ONE dedicated ChatGPT chat:
  https://chatgpt.com/c/6b1c438d-04dc-83ec-ae7f-a6b64072fc6d
- USER RULE: use only that single ChatGPT chat for ALL Web Story image
  generation — never create another chat for story images.
- Detailed prompts: same phone, same blue bicycle, empty dark bottom,
  no text/letters/numbers/logos in image; Hindi stays HTML panel below.
- Crop fix: photo-ram-gallery top_frac 0.06 -> 0.0 (phone top was cut).
  Cover chips (8 GB RAM / 128 GB स्टोरेज) sit on empty areas, bicycle clear.
  Captions below image, nothing covering phone/bicycle. Page 5 reuses saved
  image (green tick visible on restart-question page — pre-existing choice).
- check.py: 7 stories OK, 0 failing. AMP validator RAM: PASS
  (preview/site-v7/stories/phone-ram-vs-storage/index.html).
- Screenshots 360x800 mock exact CSS (real AMP player pending):
  preview/v7-ram-page1..6-360x800.png + preview/v7-ram-contact-sheet.png.
- Binary webp assets need browser-upload route before any branch push.
- Spend Rs 0.

## v8 long-jump ChatGPT images (2026-12-12, local only — NOT pushed, NOT live)
- Remaining drawn pages replaced: p2 "दो अलग जगहें" photo-two-places
  (assets-src/longjump-two-places.webp, aerial runway, yellow mark bottom,
  white board+pit ahead; HTML chips टेकऑफ बोर्ड/शुरुआती निशान do not cover
  mark/board), p4 "पैर कहाँ पड़ा?" photo-board (longjump-board.webp, shoe flat
  whole on board, coach crouched blurred watching), p5 "पूरा क्रम" photo-sequence
  (longjump-sequence.webp, 3 panels mark->run-up->board). Hindi headings/captions
  EXACT unchanged, caption dark panel below image, covers no subject.
- Images ChatGPT-generated in NEW single chat (Ankit approved): daredevil1794
  account in cloud browser, https://chatgpt.com/c/6b1c4cdb-ce00-83ec-94c2-319dc3bb8c1d
  Old chat 6b1c438d... was his other (Ankit Chauhan) account, did not load under
  daredevil1794. Rule stands: only this one chat for all story images.
- Generator PHOTOS crops 720x1120 (top_frac .02/.05/.06). check.py: 7 stories OK.
  AMP validator long-jump: PASS (preview/site-v8/.../index.html).
- Screenshots 360x800 mock exact CSS (real AMP player pending):
  preview/v8-longjump-page1..5-360x800.png + v8-longjump-contact-sheet.png.
  Inspected all 5: Hindi readable, chips clear, shoes/mark/board whole.
- Binary webp need browser-upload route before push (push_files UTF-8 only).
- Spend Rs 0.

## Publish verified + queue-image plan (2026-12-12 ~01:00 IST)
- Ankit said "publish" 2026-12-12 00:16 IST; improved long-jump story went
  live, then remaining pages got ChatGPT photos (v8) and were published.
  Verified as outsider 2026-12-12 ~01:02 IST: live story opens with title
  "लॉन्ग जंप का रन-अप कहाँ से शुरू करें?" and all 5 page headings/captions;
  homepage opens. RAM story queued for 2026-12-12 19:00 IST scheduled run;
  evening verification cron already set (20:06 IST).
- Queue 13–17 Dec still has drawn scenes. Detailed ChatGPT prompts for all
  five stories saved: content/chatgpt-prompts-13-17dec.md (one-chat rule,
  daredevil1794 chat 6b1c4cdb). Next: generate 13 Dec warm-up images first,
  before its 19:00 publish; then cache/log/DNS/prep in date order.

## Cloudflare Pages deploy (2026-12-12 ~09:48 IST)
- Cloudflare connector connected; Pages project `fit-aur-tech-hindi` created (free, no card/domain), production branch main, direct upload via API.
- Live: https://fit-aur-tech-hindi.pages.dev/ — verified outsider curl 200 homepage + long-jump story (title correct) + page-2 image 200. Deployment d9e01d93.
- Built published-only (1 story); RAM story NOT on Cloudflare yet (queued 2026-12-12 19:00 IST; URL falls back to homepage). GitHub Pages untouched, still 200.
- Caveats: story jpgs on Cloudflare recompressed to 640px wide (connector argument-size limit); canonical/sitemap URLs inside pages still point to GitHub Pages domain — decide primary domain before Search Console. Daily 19:00 automation still deploys GitHub Pages only; Cloudflare needs redeploy per publish (or Git connect) — not yet automated.
- Spend Rs 0.

## v9 warm-up ChatGPT images (2026-12-12)
- 13 Dec warm-up story (03-warm-up, 6 pages): 4 ChatGPT images generated in the
  ONE daredevil1794 chat 6b1c4cdb (cover tying shoelace / light jog / shoulder
  rolls / high-knee drills; same athlete, red shoes, track, no text in images).
  Saved assets-src/warmup-{cover,jog,mobility,drills}.webp; pages wired
  cover/jog/mobility/drills/jog/drills in scripts/build.py photo scenes.
  Hindi headings/captions unchanged.
- check.py: 7 stories OK, 0 failing. AMP validator warm-up: PASS
  (preview/site-v9/stories/warm-up-before-running/index.html).
- Screenshots 360x800 mock exact CSS: preview/v9-warmup-page1..6-360x800.png
  + v9-warmup-contact-sheet.png. Inspected all 6: athlete whole, both red
  shoes visible, caption panel below covers nothing, Hindi readable.
- Queued for 2026-12-13 19:00 IST publish (not published early). Next image
  check set: 14 Dec cache story, 2026-12-13 15:38 IST, same one-chat way.
- Spend Rs 0.

## v10 browser-cache ChatGPT images (2026-12-13)
- 14 Dec cache story (04-browser-cache, 6 pages): 4 ChatGPT images generated
  in the ONE daredevil1794 chat 6b1c4cdb (cover fast-load / saved copies /
  old faded copy / fresh reload; same smartphone, same blue-bicycle website
  scene, no text in images). Saved assets-src/cache-{cover,saved,old,fresh}.webp;
  pages wired cover/saved/old/fresh/saved/fresh in scripts/build.py photo scenes.
  Hindi headings/captions unchanged.
- check.py: 7 stories OK, 0 failing. AMP validator cache: PASS
  (preview/site-v10/stories/browser-cache-kya-hai/index.html).
- Screenshots 360x800 mock exact CSS: preview/v10-cache-page1..6-360x800.png
  + v10-cache-contact-sheet.png. Inspected all 6: phone whole, bicycle clear,
  caption panel below covers nothing, Hindi readable.
- Queued for 2026-12-14 19:00 IST publish (not published early). Next image
  check set: 15 Dec workout-log story, 2026-12-14 15:38 IST, same one-chat way.
- Spend Rs 0.

## v11 workout-log ChatGPT images (2026-12-14)
- 15 Dec workout-log story (05-workout-log, 6 pages): 4 ChatGPT images generated
  in the ONE daredevil1794 chat 6b1c4cdb (cover notebook+shoes sunrise / hand
  writing one abstract line / rising bar-chart bars, no numbers / rest day
  closed notebook+shoes+bottle; same notebook, pen, bench, red shoes, blank
  ruled lines only, no readable writing/text in images). Saved
  assets-src/log-{cover,writing,progress,rest}.webp; pages wired
  cover/writing/progress/progress/rest/writing in scripts/build.py photo scenes.
  Hindi headings/captions unchanged.
- check.py: 7 stories OK, 0 failing. AMP validator workout-log: PASS
  (preview/site-v11/stories/workout-log-kaise-rakhen/index.html).
- Screenshots 360x800 mock exact CSS: preview/v11-log-page1..6-360x800.png
  + v11-log-contact-sheet.png. Inspected all 6: notebook/shoes whole, caption
  panel below covers nothing, Hindi readable.
- Queued for 2026-12-15 19:00 IST publish (not published early). Next image
  check set: 16 Dec DNS story, 2026-12-15 15:38 IST, same one-chat way.
- Spend Rs 0.

## v12 DNS ChatGPT images (2026-12-15)
- 16 Dec DNS story (06-dns, 6 pages): 4 ChatGPT images generated in the
  ONE daredevil1794 chat 6b1c4cdb (cover phone+pin+server / asking directory /
  answer blank tag / connected website; same smartphone, glowing network
  nodes, dark blue, no text/letters/numbers/logos in images). Saved
  assets-src/dns-{cover,asking,answer,connected}.webp; pages wired
  cover/asking/answer/connected/asking/answer in scripts/build.py photo scenes.
  Hindi headings/captions unchanged.
- check.py: 7 stories OK, 0 failing. AMP validator DNS: PASS
  (preview/site-v12/stories/dns-website-kaise-khulti-hai/index.html).
- Screenshots 360x800 mock exact CSS: preview/v12-dns-page1..6-360x800.png
  + v12-dns-contact-sheet.png. Inspected all 6: phone whole, caption panel
  below covers nothing, Hindi readable.
- Queued for 2026-12-16 19:00 IST publish (not published early). Next image
  check set: 17 Dec long-jump-prep story, 2026-12-16 15:38 IST, same one-chat way.
- Spend Rs 0.

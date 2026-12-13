# Fit Aur Tech Hindi — Blogger automation (prepared pilot)

Status: prepared and locally validated. NOT pushed to GitHub, NO blog created,
NO draft created, nothing published. Manual-only workflow; default is validation.

## What was fixed vs the uploaded pilot
1. Validation success exited with code 1 (SystemExit with a string), so the
   workflow's first step would fail before ever creating a draft. Now exit 0.
2. Input path is an argument (`--input`), default `content/blogger/browser-cache.json`.
3. Exact-title dedupe check across live + draft posts before creating.
4. Placeholder / labels / title / <h2> validation; Google error message shown
   (no secret values printed).

## Routes
A. Pilot draft only (recommended first): one manual draft, phone-check, then decide.
B. Full daily automation: article generated with each Web Story, scheduled publish,
   dedupe ledger, story cross-links, reporting. Only after A works end-to-end.
C. No OAuth: Muse prepares HTML, Ankit/Muse pastes in Blogger dashboard manually.
   Zero secrets, but manual every time.

## One-time setup (Ankit's steps, secrets never in chat)
1. Confirm/create the Fit Aur Tech blog on blogger.com (check existing blogs first,
   do not duplicate). Note the blog ID from the dashboard URL.
2. Google Cloud Console: create/select project, enable Blogger API v3.
3. OAuth consent: External. IMPORTANT: while publishing status is "Testing",
   refresh tokens expire in 7 days. For lasting automation set "In production"
   before generating the final refresh token, then re-consent.
4. Create OAuth client (Desktop app), generate a refresh token with scope
   https://www.googleapis.com/auth/blogger (access_type=offline, prompt=consent).
5. GitHub repo Ankitchauhan1794/fit-aur-tech-hindi -> Settings -> Secrets and
   variables -> Actions: add BLOGGER_BLOG_ID, BLOGGER_CLIENT_ID,
   BLOGGER_CLIENT_SECRET, BLOGGER_REFRESH_TOKEN. Paste only there, never in chat.
6. Push these files, run workflow manually with create_draft=false (validation),
   then once with create_draft=true. Save the returned draft ID.
7. After any timeout, check Blogger drafts before retrying (duplicate risk is
   reduced by the title check, not eliminated if the first request is in flight).

## Before publishing any draft
- Real-phone check, screenshots added, menu labels verified.
- Every link opened as an outsider (incognito), including the Web Story link.
  The browser-cache story is queued for 14 Dec 19:00 IST; do not publish the
  article with a story link before that story is live and verified.
- Ask Ankit: live karun ya schedule karun? (standing public-post rule)

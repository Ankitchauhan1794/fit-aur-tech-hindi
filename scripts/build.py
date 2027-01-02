#!/usr/bin/env python3
"""Fit Aur Tech Hindi: validate stories and build static site + AMP Web Stories.

Design v5 (shared generator rules, so the old readability bug cannot return):
- Every story page: scene image full-bleed at the top (own PIL drawing or
  AI-generated photo from assets-src/, no burned-in text), below it a solid
  dark panel with Hindi heading + short caption in HTML.
- No big English boxes, no repeated tap strip. Caption <= 280 chars.
- Panel bottom-padded for player controls; image touches the top edge.
- Poster 960x1280 (3:4), cover art/photo only, no burned-in title text.
"""
import argparse, html, json, os, shutil
from pathlib import Path
from editorial import blogger_item, errors as editorial_errors

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("SITE_DIR", ROOT / "site"))
BASE_URL = os.environ.get("BASE_URL", "https://fit-aur-tech-hindi.pages.dev").rstrip("/")  # Cloudflare = primary
PUBLISHER = "Fit Aur Tech Hindi"
PANEL = "#14202b"          # solid dark text panel on every page
SCENES = {"cover","speed","rhythm","board","mark","practice","two-places","sequence",
 "phone-numbers","gallery","editor","summary","question","answer",
 "bicycle-gallery","bicycle-editor","bicycle-saved","bicycle-answer",
 "warmup","cache","log","dns","prep","photo-cover","photo-rhythm","photo-rhythm-steps",
 "photo-ram-cover","photo-ram-gallery","photo-ram-editor","photo-ram-saved",
 "photo-two-places","photo-board","photo-sequence",
 "photo-warmup-cover","photo-warmup-jog","photo-warmup-mobility","photo-warmup-drills",
 "photo-cache-cover","photo-cache-saved","photo-cache-old","photo-cache-fresh",
 "photo-log-cover","photo-log-writing","photo-log-progress","photo-log-rest",
 "photo-dns-cover","photo-dns-asking","photo-dns-answer","photo-dns-connected","photo-prep-cover","photo-prep-check","photo-prep-drills","photo-prep-runup",
 "photo-storage-cover","photo-storage-downloads","photo-storage-whatsapp",
 "photo-storage-cache","photo-storage-happy",
 "photo-winter-cover","photo-winter-warmup","photo-winter-breath","photo-winter-dry","photo-winter-poster",
 "photo-whatsapp-cover","photo-whatsapp-pin","photo-whatsapp-self","photo-whatsapp-viewonce","photo-whatsapp-lock",
 "photo-leg-cover","photo-leg-squat","photo-leg-lunge","photo-leg-calf","photo-leg-finish",
 "photo-1600m-cover","photo-1600m-steady","photo-1600m-third","photo-1600m-sprint","photo-1600m-practice",
 "photo-form-cover","photo-form-notice","photo-form-studio","photo-form-sign",
 "photo-rest-cover","photo-rest-tired","photo-rest-sleep","photo-rest-stretch","photo-rest-walk",
 "photo-upi-cover","photo-upi-qr","photo-upi-pin","photo-upi-call","photo-upi-shield",
 "photo-strength-cover","photo-strength-dumbbell","photo-strength-protein","photo-strength-walk","photo-strength-home",
 "photo-sim-cover","photo-sim-tray","photo-sim-permission","photo-sim-lost","photo-sim-shield",
 "photo-protein-cover","photo-protein-raid","photo-protein-seal","photo-protein-price","photo-protein-bill",
 "photo-123pay-cover","photo-123pay-send","photo-123pay-qr","photo-123pay-balance","photo-123pay-phones",
 "photo-doping-cover","photo-doping-parliament","photo-doping-jail","photo-doping-ban","photo-doping-doctor",
 "photo-arattai-cover","photo-arattai-meeting","photo-arattai-bridge","photo-arattai-ailabel","photo-arattai-feedback",
 "photo-gulveer-cover","photo-gulveer-finish","photo-gulveer-record","photo-gulveer-pace","photo-gulveer-mile",
 "photo-refund-cover","photo-refund-person","photo-refund-shop","photo-refund-money","photo-refund-auto",
 "photo-vault-cover","photo-vault-bar","photo-vault-runup","photo-vault-sprint","photo-vault-finish",
 "photo-aadhaar-cover","photo-aadhaar-app","photo-aadhaar-email","photo-aadhaar-otp","photo-aadhaar-face",
 "photo-charani-cover","photo-charani-bowl","photo-charani-spin","photo-charani-wicket","photo-charani-celebrate",
 "photo-sms-cover","photo-sms-bank","photo-sms-calendar","photo-sms-phone","photo-sms-email",
 "photo-newyear-cover","photo-newyear-start","photo-newyear-progress","photo-newyear-nearby","photo-newyear-plan",
 "photo-fraudcomp-cover","photo-fraudcomp-money","photo-fraudcomp-report","photo-fraudcomp-once","photo-fraudcomp-bank",
 "photo-marathon-cover","photo-marathon-elite","photo-marathon-record","photo-marathon-finish","photo-marathon-indian",
 "photo-discount-cover","photo-discount-price","photo-discount-calendar","photo-discount-sponsored","photo-discount-check",
 "photo-sree-cover","photo-sree-runup","photo-sree-rehab","photo-sree-flight","photo-sree-target",
 "photo-emi-cover","photo-emi-notice","photo-emi-call","photo-emi-unlock","photo-emi-shield"}
# AI-generated photo scenes: scene -> (assets-src file, crop-top fraction, out w, out h)
PHOTOS = {
 "photo-cover":  ("longjump-cover.webp",  0.04, 720, 1152),
 "photo-rhythm": ("longjump-rhythm.webp", 0.03, 720, 1120),
 # RAM story v6: AI images replace drawn scenes (user rejected drawn version).
 # Sources are 1152x2048; crop keeps the whole phone + bicycle in frame.
 "photo-ram-cover":   ("ram-cover.webp",   0.02, 720, 1120),
 "photo-ram-gallery": ("ram-gallery.webp", 0.0, 720, 1120),
 "photo-ram-editor":  ("ram-editor.webp",  0.05, 720, 1120),
 "photo-ram-saved":   ("ram-saved.webp",   0.05, 720, 1120),
 # Long jump v8: ChatGPT images replace remaining drawn pages 2/4/5.
 "photo-two-places": ("longjump-two-places.webp", 0.02, 720, 1120),
 "photo-board":      ("longjump-board.webp",      0.05, 720, 1120),
 "photo-sequence":   ("longjump-sequence.webp",   0.06, 720, 1120),
 # Warm-up v9 (13 Dec): ChatGPT images, same athlete/red shoes/track.
 "photo-warmup-cover":    ("warmup-cover.webp",    0.0, 720, 1120),
 "photo-warmup-jog":      ("warmup-jog.webp",      0.0, 720, 1120),
 "photo-warmup-mobility": ("warmup-mobility.webp", 0.0, 720, 1120),
 "photo-warmup-drills":   ("warmup-drills.webp",   0.0, 720, 1120),
 # Browser cache (14 Dec): ChatGPT images, same phone/blue bicycle website.
 "photo-cache-cover": ("cache-cover.webp", 0.0, 720, 1120),
 "photo-cache-saved": ("cache-saved.webp", 0.0, 720, 1120),
 "photo-cache-old":   ("cache-old.webp",   0.0, 720, 1120),
 "photo-cache-fresh": ("cache-fresh.webp", 0.0, 720, 1120),
 # Workout log (15 Dec): ChatGPT images, same notebook/pen/bench/red shoes.
 "photo-log-cover":    ("log-cover.webp",    0.0, 720, 1120),
 "photo-log-writing":  ("log-writing.webp",  0.0, 720, 1120),
 "photo-log-progress": ("log-progress.webp", 0.0, 720, 1120),
 "photo-log-rest":     ("log-rest.webp",     0.0, 720, 1120),
 # DNS (16 Dec): ChatGPT images, same phone/glowing network nodes, dark blue.
 "photo-dns-cover":     ("dns-cover.webp",     0.0, 720, 1120),
 "photo-dns-asking":    ("dns-asking.webp",    0.0, 720, 1120),
 "photo-dns-answer":    ("dns-answer.webp",    0.0, 720, 1120),
 "photo-dns-connected": ("dns-connected.webp", 0.0, 720, 1120),
 # Phone storage (19 Dec): ChatGPT one-chat photos.
 "photo-storage-cover":     ("storage-cover.webp",     0.0, 720, 1120),
 "photo-storage-downloads": ("storage-downloads.webp", 0.0, 720, 1120),
 "photo-storage-whatsapp":  ("storage-whatsapp.webp",  0.0, 720, 1120),
 "photo-storage-cache":     ("storage-cache.webp",     0.0, 720, 1120),
 "photo-storage-happy":     ("storage-happy.webp",     0.0, 720, 1120),
 # Winter running (20 Dec): ChatGPT one-chat photos.
 "photo-winter-cover":  ("winter-cover.webp",  0.0, 720, 1120),
 "photo-winter-warmup": ("winter-warmup.webp", 0.0, 720, 1120),
 "photo-winter-breath": ("winter-breath.webp", 0.0, 720, 1120),
 "photo-winter-dry":    ("winter-dry.webp",    0.0, 720, 1120),
 "photo-winter-poster": ("winter-poster.webp", 0.0, 720, 1120),
 # WhatsApp features (21 Dec): ChatGPT one-chat photos.
 "photo-whatsapp-cover": ("whatsapp-cover.webp", 0.0, 720, 1120),
 "photo-whatsapp-pin": ("whatsapp-pin.webp", 0.0, 720, 1120),
 "photo-whatsapp-self": ("whatsapp-self.webp", 0.0, 720, 1120),
 "photo-whatsapp-viewonce": ("whatsapp-viewonce.webp", 0.0, 720, 1120),
 "photo-whatsapp-lock": ("whatsapp-lock.webp", 0.0, 720, 1120),
 # Leg strength home (21 Dec): ChatGPT one-chat photos.
 "photo-leg-cover": ("leg-cover.webp", 0.0, 720, 1120),
 "photo-leg-squat": ("leg-squat.webp", 0.0, 720, 1120),
 "photo-leg-lunge": ("leg-lunge.webp", 0.0, 720, 1120),
 "photo-leg-calf": ("leg-calf.webp", 0.0, 720, 1120),
 "photo-leg-finish": ("leg-finish.webp", 0.0, 720, 1120),
 # 1600m last-400 (23 Dec): ChatGPT one-chat photos, daredevil1794.
 "photo-1600m-cover": ("1600m-cover.webp", 0.0, 720, 1120),
 "photo-1600m-steady": ("1600m-steady.webp", 0.0, 720, 1120),
 "photo-1600m-third": ("1600m-third.webp", 0.0, 720, 1120),
 "photo-1600m-sprint": ("1600m-sprint.webp", 0.0, 720, 1120),
 "photo-1600m-practice": ("1600m-practice.webp", 0.0, 720, 1120),
 # Form photo size (23 Dec): ChatGPT photos, second account one chat.
 "photo-form-cover": ("form-cover.webp", 0.0, 720, 1120),
 "photo-form-notice": ("form-notice.webp", 0.0, 720, 1120),
 "photo-form-studio": ("form-studio.webp", 0.0, 720, 1120),
 "photo-form-sign": ("form-sign.webp", 0.0, 720, 1120),
 "photo-rest-cover": ("rest-cover.webp", 0.0, 720, 1120),
 "photo-rest-tired": ("rest-tired.webp", 0.0, 720, 1120),
 "photo-rest-sleep": ("rest-sleep.webp", 0.0, 720, 1120),
 "photo-rest-stretch": ("rest-stretch.webp", 0.0, 720, 1120),
 "photo-rest-walk": ("rest-walk.webp", 0.0, 720, 1120),
 "photo-upi-cover": ("upi-cover.webp", 0.0, 720, 1120),
 "photo-upi-qr": ("upi-qr.webp", 0.0, 720, 1120),
 "photo-upi-pin": ("upi-pin.webp", 0.0, 720, 1120),
 "photo-upi-call": ("upi-call.webp", 0.0, 720, 1120),
 "photo-upi-shield": ("upi-shield.webp", 0.0, 720, 1120),
 "photo-strength-cover": ("strength-cover.webp", 0.0, 720, 1120),
 "photo-strength-dumbbell": ("strength-dumbbell.webp", 0.0, 720, 1120),
 "photo-strength-protein": ("strength-protein.webp", 0.0, 720, 1120),
 "photo-strength-walk": ("strength-walk.webp", 0.0, 720, 1120),
 "photo-strength-home": ("strength-cover.webp", 0.0, 720, 1120),
 "photo-sim-cover": ("sim-cover.webp", 0.0, 720, 1120),
 "photo-sim-tray": ("sim-tray.webp", 0.0, 720, 1120),
 "photo-sim-permission": ("sim-permission.webp", 0.0, 720, 1120),
 "photo-sim-lost": ("sim-lost.webp", 0.0, 720, 1120),
 "photo-sim-shield": ("sim-shield.webp", 0.0, 720, 1120),
 "photo-prep-cover": ("browser-download-20261217T173436.236626803Z-2-Athlete_s_Long_Jump_at_Sunrise.png", 0.0, 720, 1120), "photo-prep-check": ("browser-download-20261217T173524.909131685Z-3-Sunrise_Long_Jump_Preparation.png", 0.0, 720, 1120), "photo-prep-drills": ("browser-download-20261217T173624.101235987Z-4-Sunrise_High-Knees_Track_Training.png", 0.0, 720, 1120), "photo-prep-runup": ("browser-download-20261217T173712.158219853Z-5-Sunrise_Long_Jump_Sprint.png", 0.0, 720, 1120),
 "photo-protein-cover": ("protein-cover.webp", 0.0, 720, 1120),
 "photo-protein-raid": ("protein-raid.webp", 0.0, 720, 1120),
 "photo-protein-seal": ("protein-seal.webp", 0.0, 720, 1120),
 "photo-protein-price": ("protein-price.webp", 0.0, 720, 1120),
 "photo-protein-bill": ("protein-bill.webp", 0.0, 720, 1120),
 "photo-123pay-cover": ("123pay-cover.webp", 0.0, 720, 1120),
 "photo-123pay-send": ("123pay-send.webp", 0.0, 720, 1120),
 "photo-123pay-qr": ("123pay-qr.webp", 0.0, 720, 1120),
 "photo-123pay-balance": ("123pay-cover.webp", 0.0, 720, 1120),
 "photo-123pay-phones": ("123pay-send.webp", 0.0, 720, 1120),
 "photo-doping-cover": ("doping-cover.webp", 0.0, 720, 1120),
 "photo-doping-parliament": ("doping-parliament.webp", 0.0, 720, 1120),
 "photo-doping-jail": ("doping-jail.webp", 0.0, 720, 1120),
 "photo-doping-ban": ("doping-ban.webp", 0.0, 720, 1120),
 "photo-doping-doctor": ("doping-doctor.webp", 0.0, 720, 1120),
 "photo-arattai-cover": ("arattai-cover.webp", 0.0, 720, 1120),
 "photo-arattai-meeting": ("arattai-meeting.webp", 0.0, 720, 1120),
 "photo-arattai-bridge": ("arattai-bridge.webp", 0.0, 720, 1120),
 "photo-arattai-ailabel": ("arattai-cover.webp", 0.0, 720, 1120),
 "photo-arattai-feedback": ("arattai-bridge.webp", 0.0, 720, 1120),
 "photo-gulveer-cover": ("gulveer-cover.webp", 0.0, 720, 1120),
 "photo-gulveer-finish": ("gulveer-finish.webp", 0.0, 720, 1120),
 "photo-gulveer-record": ("gulveer-record.webp", 0.0, 720, 1120),
 "photo-gulveer-pace": ("gulveer-cover.webp", 0.0, 720, 1120),
 "photo-gulveer-mile": ("gulveer-finish.webp", 0.0, 720, 1120),
 "photo-refund-cover": ("refund-cover.webp", 0.0, 720, 1120),
 "photo-refund-person": ("refund-person.webp", 0.0, 720, 1120),
 "photo-refund-shop": ("refund-shop.webp", 0.0, 720, 1120),
 "photo-refund-money": ("refund-money.webp", 0.0, 720, 1120),
 "photo-refund-auto": ("refund-auto.webp", 0.0, 720, 1120),
 "photo-vault-cover": ("vault-bar.webp", 0.0, 720, 1120),
 "photo-vault-bar": ("vault-cover.webp", 0.0, 720, 1120),
 "photo-vault-runup": ("vault-runup.webp", 0.0, 720, 1120),
 "photo-vault-sprint": ("vault-sprint.webp", 0.0, 720, 1120),
 "photo-vault-finish": ("vault-finish.webp", 0.0, 720, 1120),
 "photo-aadhaar-cover": ("aadhaar-cover.webp", 0.0, 720, 1120),
 "photo-aadhaar-app": ("aadhaar-app.webp", 0.0, 720, 1120),
 "photo-aadhaar-email": ("aadhaar-email.webp", 0.0, 720, 1120),
 "photo-aadhaar-otp": ("aadhaar-app.webp", 0.0, 720, 1120),
 "photo-aadhaar-face": ("aadhaar-cover.webp", 0.0, 720, 1120),
 "photo-charani-cover": ("charani-cover.webp", 0.0, 720, 1120),
 "photo-charani-bowl": ("charani-bowl.webp", 0.0, 720, 1120),
 "photo-charani-spin": ("charani-spin.webp", 0.0, 720, 1120),
 "photo-charani-wicket": ("charani-wicket.webp", 0.0, 720, 1120),
 "photo-charani-celebrate": ("charani-celebrate.webp", 0.0, 720, 1120),
 "photo-sms-cover": ("sms-cover.webp", 0.0, 720, 1120),
 "photo-sms-bank": ("sms-bank.webp", 0.0, 720, 1120),
 "photo-sms-calendar": ("sms-calendar.webp", 0.0, 720, 1120),
 "photo-sms-phone": ("sms-phone.webp", 0.0, 720, 1120),
 "photo-sms-email": ("sms-cover.webp", 0.0, 720, 1120),
 "photo-newyear-cover": ("newyear-cover.webp", 0.0, 720, 1120),
 "photo-newyear-start": ("newyear-start.webp", 0.0, 720, 1120),
 "photo-newyear-progress": ("newyear-progress.webp", 0.0, 720, 1120),
 "photo-newyear-nearby": ("newyear-nearby.webp", 0.0, 720, 1120),
 "photo-newyear-plan": ("newyear-plan.webp", 0.0, 720, 1120),
 "photo-fraudcomp-cover": ("fraudcomp-cover.webp", 0.0, 720, 1120),
 "photo-fraudcomp-money": ("fraudcomp-money.webp", 0.0, 720, 1120),
 "photo-fraudcomp-report": ("fraudcomp-report.webp", 0.0, 720, 1120),
 "photo-fraudcomp-once": ("fraudcomp-cover.webp", 0.0, 720, 1120),
 "photo-fraudcomp-bank": ("fraudcomp-report.webp", 0.0, 720, 1120),
 "photo-marathon-cover": ("marathon-cover.webp", 0.0, 720, 1120),
 "photo-marathon-elite": ("marathon-elite.webp", 0.0, 720, 1120),
 "photo-marathon-record": ("marathon-record.webp", 0.0, 720, 1120),
 "photo-marathon-finish": ("marathon-finish.webp", 0.0, 720, 1120),
 "photo-marathon-indian": ("marathon-indian.webp", 0.0, 720, 1120),
 "photo-discount-cover": ("discount-cover.webp", 0.0, 720, 1120),
 "photo-discount-price": ("discount-price.webp", 0.0, 720, 1120),
 "photo-discount-calendar": ("discount-calendar.webp", 0.0, 720, 1120),
 "photo-discount-sponsored": ("discount-cover.webp", 0.0, 720, 1120),
 "photo-discount-check": ("discount-price.webp", 0.0, 720, 1120),
 "photo-sree-cover": ("sree-cover.webp", 0.0, 720, 1120),
 "photo-sree-runup": ("sree-runup.webp", 0.0, 720, 1120),
 "photo-sree-rehab": ("sree-rehab.webp", 0.0, 720, 1120),
 "photo-sree-flight": ("sree-flight.webp", 0.0, 720, 1120),
 "photo-sree-target": ("sree-target.webp", 0.0, 720, 1120),
 "photo-emi-cover": ("emi-cover.webp", 0.0, 720, 1120),
 "photo-emi-notice": ("emi-notice.webp", 0.0, 720, 1120),
 "photo-emi-call": ("emi-call.webp", 0.0, 720, 1120),
 "photo-emi-unlock": ("emi-unlock.webp", 0.0, 720, 1120),
 "photo-emi-shield": ("emi-shield.webp", 0.0, 720, 1120),
}
# Rhythm fallback (video unavailable in region): 3 AI step moments stacked.
STEP_PHOTOS = ["rhythm-step-1.webp", "rhythm-step-2.webp", "rhythm-step-3.webp"]
STEP_W, STEP_H = 720, 1240   # 3 panels + separators; both shoes kept in every crop
SCENE_W, SCENE_H = 720, 800

def validate(story, published_ids=(), published_keys=()):
    errs = []
    for f in ("id", "slug", "title", "category", "topic", "example_key", "pages", "source"):
        if not story.get(f): errs.append(f"missing {f}")
    if errs: return errs
    if story["category"] not in ("fitness", "computer-science"): errs.append("bad category")
    if story["id"] in published_ids: errs.append("duplicate id")
    if story["example_key"] in published_keys: errs.append("duplicate topic+example")
    if not (5 <= len(story["pages"]) <= 7): errs.append("pages must be 5-7")
    for i, p in enumerate(story["pages"], 1):
        if not p.get("scene"): errs.append(f"page {i}: missing scene")
        elif p["scene"] not in SCENES: errs.append(f"page {i}: unknown scene {p['scene']}")
        if p.get("big"): errs.append(f"page {i}: 'big' box not allowed in design v2")
        n = len(p.get("heading", "")) + len(p.get("body", ""))
        if n > 280: errs.append(f"page {i}: caption {n} chars > 280")
        if not p.get("heading"): errs.append(f"page {i}: missing heading")  # body optional (cover)
        if p.get("scene") in PHOTOS and not (ROOT / "assets-src" / PHOTOS[p["scene"]][0]).exists():
            errs.append(f"page {i}: photo missing assets-src/{PHOTOS[p['scene']][0]}")
        if p.get("scene") == "photo-rhythm-steps":
            for f in STEP_PHOTOS:
                if not (ROOT / "assets-src" / f).exists():
                    errs.append(f"page {i}: step photo missing assets-src/{f}")
    blob = " ".join(p.get("heading", "") + " " + p.get("body", "") for p in story["pages"])
    for bad in ("गारंटी", "इलाज होगा", "बीमारी ठीक"):
        if bad in blob and story["category"] == "fitness":
            errs.append(f"fitness claim not allowed: {bad}")
    if len(blob) < 180: errs.append("story too thin")
    return errs

# ---------- own artwork ----------
def font(size, bold=True):
    from PIL import ImageFont
    for c in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
              else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"):
        if os.path.exists(c):
            try: return ImageFont.truetype(c, size)
            except Exception: pass
    return ImageFont.load_default()

def hex2rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def gradient(d, w, h, top, bottom):
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))

def shoe(d, x, y, s=1.0, color=(230, 81, 0), flip=False):
    """Simple running shoe, toe pointing right (or left if flip). s = scale."""
    m = -1 if flip else 1
    def P(dx, dy): return (x + m * dx * s, y + dy * s)
    d.polygon([P(0, 0), P(30, -70), P(95, -95), P(150, -70), P(235, -25), P(250, 0)], fill=color)
    d.polygon([P(-8, 0), P(258, 0), P(258, 26), P(-8, 26)], fill=(255, 255, 255))      # sole
    d.polygon([P(-8, 26), P(258, 26), P(258, 38), P(-8, 38)], fill=(40, 40, 40))
    for i in range(3):  # laces
        d.line([P(105 + i * 32, -82 + i * 10), P(135 + i * 32, -55 + i * 10)], fill=(255, 255, 255), width=max(3, int(7 * s)))

def footprint(im, cx, cy, angle=0, color=(255, 255, 255), s=1.0):
    from PIL import Image, ImageDraw
    w, h = int(90 * s), int(210 * s)
    fp = Image.new("RGBA", (w, h), (0, 0, 0, 0)); fd = ImageDraw.Draw(fp)
    fd.ellipse([w*0.12, 0, w*0.88, h*0.62], fill=color + (235,))       # sole
    fd.ellipse([w*0.22, h*0.72, w*0.78, h*0.99], fill=color + (235,))  # heel
    fp = fp.rotate(angle, expand=True, resample=Image.BICUBIC)
    im.paste(fp, (int(cx - fp.width / 2), int(cy - fp.height / 2)), fp)

def runway_perspective(d, w, h, c1):
    d.polygon([(w*0.30, h*0.30), (w*0.70, h*0.30), (w*0.98, h), (w*0.02, h)], fill=(198, 110, 62))
    d.line([(w*0.30, h*0.30), (w*0.02, h)], fill=(255, 255, 255), width=10)
    d.line([(w*0.70, h*0.30), (w*0.98, h)], fill=(255, 255, 255), width=10)
    d.line([(w*0.50, h*0.30), (w*0.50, h)], fill=(255, 255, 255), width=5)

def runner(d, cx, cy, s=1.0, color=(20, 32, 43)):
    """Stick-silhouette runner, facing right."""
    W = max(6, int(26 * s))
    d.ellipse([cx + 40*s, cy - 300*s, cx + 130*s, cy - 210*s], fill=color)          # head
    d.line([(cx + 70*s, cy - 215*s), (cx, cy - 60*s)], fill=color, width=W)          # torso
    d.line([(cx + 55*s, cy - 190*s), (cx + 165*s, cy - 110*s)], fill=color, width=W) # front arm
    d.line([(cx + 55*s, cy - 190*s), (cx - 70*s, cy - 120*s)], fill=color, width=W)  # back arm
    d.line([(cx, cy - 60*s), (cx + 150*s, cy - 30*s)], fill=color, width=W)          # front thigh
    d.line([(cx + 150*s, cy - 30*s), (cx + 140*s, cy + 110*s)], fill=color, width=W) # front shin
    d.line([(cx, cy - 60*s), (cx - 130*s, cy + 30*s)], fill=color, width=W)          # back thigh
    d.line([(cx - 130*s, cy + 30*s), (cx - 230*s, cy - 20*s)], fill=color, width=W)  # back shin

def phone(d, x, y, w, h, screen=(240, 248, 255)):
    d.rounded_rectangle([x, y, x + w, y + h], radius=42, fill=(25, 30, 38))
    d.rounded_rectangle([x + 16, y + 16, x + w - 16, y + h - 16], radius=30, fill=screen)
    d.ellipse([x + w/2 - 9, y + 30, x + w/2 + 9, y + 48], fill=(25, 30, 38))

def photo_in(d, x, y, w, h):
    """The same simple 'photo' reused in gallery and editor scenes."""
    d.rectangle([x, y, x + w, y + h], fill=(135, 206, 250))
    d.ellipse([x + w*0.68, y + h*0.08, x + w*0.90, y + h*0.36], fill=(255, 213, 79))  # sun
    d.polygon([(x, y + h), (x + w*0.42, y + h*0.38), (x + w*0.72, y + h)], fill=(46, 125, 50))
    d.polygon([(x + w*0.40, y + h), (x + w*0.74, y + h*0.48), (x + w, y + h)], fill=(27, 94, 32))


def bicycle(d, cx, cy, s=1.0, color=(21, 101, 192)):
    """Simple blue bicycle, side view. s=scale, cy = wheel-centre line."""
    r = 62 * s; lw = max(4, int(11 * s))
    x1, x2 = cx - 105 * s, cx + 105 * s
    for wx in (x1, x2):
        d.ellipse([wx - r, cy - r, wx + r, cy + r], outline=(38, 50, 64), width=lw)
        d.ellipse([wx - 8*s, cy - 8*s, wx + 8*s, cy + 8*s], fill=(38, 50, 64))
    seat = (cx - 45*s, cy - 105*s); head = (cx + 78*s, cy - 100*s); crank = (cx - 5*s, cy - 5*s)
    for a, b in [(seat, head), (seat, crank), (head, crank), (seat, (x1, cy)), (head, (x2, cy))]:
        d.line([a, b], fill=color, width=lw)
    d.line([(seat[0] - 30*s, seat[1] - 8*s), (seat[0] + 28*s, seat[1] - 8*s)], fill=(38, 50, 64), width=lw)  # saddle
    d.line([(head[0], head[1] - 26*s), (head[0] + 34*s, head[1] - 34*s)], fill=(38, 50, 64), width=lw)      # handlebar

def bicycle_photo(d, x, y, w, h, zoom=1.0):
    """The same blue-bicycle photo reused across the RAM story."""
    d.rectangle([x, y, x + w, y + h], fill=(179, 229, 252))
    d.ellipse([x + w*0.76, y + h*0.06, x + w*0.94, y + h*0.26], fill=(255, 213, 79))
    d.rectangle([x, y + h*0.78, x + w, y + h], fill=(129, 199, 132))
    bicycle(d, x + w/2, y + h*0.66, s=(w/340.0) * zoom)

def draw_scene(story, scene):
    from PIL import Image, ImageDraw
    c1, c2 = hex2rgb(story["colors"][0]), hex2rgb(story["colors"][1])
    W, H = SCENE_W, SCENE_H
    im = Image.new("RGB", (W, H), c1); d = ImageDraw.Draw(im)
    gradient(d, W, H, c2, c1)

    if scene == "cover":                       # shoe at start tape, runway ahead
        d.rectangle([0, H*0.30, W, H], fill=(120, 170, 90))
        runway_perspective(d, W, H, c1)
        d.rectangle([W*0.10, H*0.80, W*0.62, H*0.845], fill=(255, 235, 59))  # start tape
        shoe(d, W*0.16, H*0.795, s=1.25, color=(21, 101, 192))
    elif scene == "speed":                     # controlled runner on runway
        d.rectangle([0, H*0.68, W, H], fill=(198, 110, 62))
        d.line([(0, H*0.68), (W, H*0.68)], fill=(255, 255, 255), width=8)
        for i in range(3):
            d.line([(60 + i*30, H*0.30 + i*70), (230 + i*30, H*0.30 + i*70)], fill=(255, 255, 255), width=10)
        runner(d, W*0.48, H*0.62, s=1.05)
    elif scene == "rhythm":                    # top-down runway, 3 footprints
        d.rectangle([W*0.18, 0, W*0.82, H], fill=(198, 110, 62))
        d.line([(W*0.18, 0), (W*0.18, H)], fill=(255, 255, 255), width=10)
        d.line([(W*0.82, 0), (W*0.82, H)], fill=(255, 255, 255), width=10)
        footprint(im, W*0.40, H*0.78, angle=8, s=1.0)
        footprint(im, W*0.62, H*0.50, angle=-8, s=1.05)
        footprint(im, W*0.40, H*0.22, angle=8, s=1.1)
    elif scene == "board":                     # takeoff board close-up + thin arrow
        d.rectangle([0, H*0.55, W, H], fill=(198, 110, 62))
        d.rectangle([W*0.55, H*0.55, W*0.78, H], fill=(245, 245, 245))       # board
        d.rectangle([W*0.78, H*0.55, W*0.86, H], fill=(211, 47, 47))         # foul line zone
        d.rectangle([W*0.86, H*0.55, W, H], fill=(237, 224, 200))            # sand
        shoe(d, W*0.30, H*0.72, s=1.15, color=(21, 101, 192))
        d.line([(W*0.62, H*0.30), (W*0.66, H*0.66)], fill=(255, 255, 255), width=6)   # thin arrow
        d.polygon([(W*0.62, H*0.70), (W*0.585, H*0.63), (W*0.665, H*0.625)], fill=(255, 255, 255))
    elif scene == "mark":                      # tape measure adjustment
        d.rectangle([0, H*0.62, W, H], fill=(198, 110, 62))
        d.rectangle([W*0.08, H*0.70, W*0.92, H*0.76], fill=(255, 235, 59))   # tape
        for i in range(9):
            x = W*0.12 + i * W*0.09
            d.line([(x, H*0.70), (x, H*0.735)], fill=(60, 60, 60), width=5)
        d.rectangle([W*0.44, H*0.52, W*0.52, H*0.82], fill=(255, 255, 255))  # marker block
        shoe(d, W*0.55, H*0.88, s=0.95, color=(21, 101, 192))
    elif scene == "practice":                  # repeated footprints up the runway
        d.rectangle([W*0.15, 0, W*0.85, H], fill=(198, 110, 62))
        d.line([(W*0.15, 0), (W*0.15, H)], fill=(255, 255, 255), width=10)
        d.line([(W*0.85, 0), (W*0.85, H)], fill=(255, 255, 255), width=10)
        for i in range(6):
            footprint(im, W*(0.38 if i % 2 == 0 else 0.64), H*(0.88 - i*0.15),
                      angle=6 if i % 2 == 0 else -6, s=0.75 + i*0.05)
    elif scene == "phone-numbers":
        phone(d, W*0.28, H*0.10, W*0.44, H*0.80)
        for (cx, cy, num, col) in [(W*0.20, H*0.28, "8", (21, 101, 192)),
                                   (W*0.80, H*0.62, "128", (0, 131, 143))]:
            d.ellipse([cx-95, cy-95, cx+95, cy+95], fill=(255, 255, 255), outline=col, width=10)
            f = font(84 if len(num) == 1 else 62)
            w = d.textlength(num, font=f); d.text((cx - w/2, cy - 48), num, font=f, fill=col)
    elif scene == "gallery":
        phone(d, W*0.24, H*0.06, W*0.52, H*0.88)
        for r in range(3):
            for c in range(3):
                x, y = W*0.285 + c*W*0.155, H*0.14 + r*H*0.24
                if r == 0 and c == 0: photo_in(d, x, y, W*0.135, H*0.20)
                else: d.rounded_rectangle([x, y, x + W*0.135, y + H*0.20], radius=12,
                                          fill=[(255, 183, 77), (129, 199, 132), (100, 181, 246)][(r + c) % 3])
    elif scene == "editor":
        phone(d, W*0.24, H*0.06, W*0.52, H*0.88)
        photo_in(d, W*0.285, H*0.14, W*0.43, H*0.44)
        for i in range(3):  # editor sliders, no text
            y = H*(0.66 + i*0.09)
            d.line([(W*0.32, y), (W*0.68, y)], fill=(120, 140, 160), width=8)
            kx = W*(0.45 + i*0.08)
            d.ellipse([kx-20, y-20, kx+20, y+20], fill=c1)
    elif scene == "summary":                   # desk (RAM) vs cupboard (storage)
        d.rectangle([W*0.06, H*0.42, W*0.46, H*0.50], fill=(141, 110, 99))   # desk top
        d.rectangle([W*0.10, H*0.50, W*0.16, H*0.86], fill=(109, 76, 65))
        d.rectangle([W*0.36, H*0.50, W*0.42, H*0.86], fill=(109, 76, 65))
        d.rectangle([W*0.14, H*0.30, W*0.30, H*0.42], fill=(255, 213, 79))   # open book/app on desk
        d.rectangle([W*0.56, H*0.16, W*0.94, H*0.86], fill=(93, 64, 55))     # cupboard
        for i in range(3):
            y = H*(0.24 + i*0.20)
            d.rectangle([W*0.60, y, W*0.90, y + H*0.15], fill=(255, 248, 225))
            d.ellipse([W*0.735, y + H*0.06, W*0.765, y + H*0.09], fill=(93, 64, 55))
    elif scene == "question":                  # restart circular arrow on phone
        phone(d, W*0.28, H*0.10, W*0.44, H*0.80, screen=(38, 50, 64))
        d.arc([W*0.36, H*0.32, W*0.64, H*0.60], start=40, end=330, fill=(255, 255, 255), width=22)
        d.polygon([(W*0.615, H*0.30), (W*0.70, H*0.38), (W*0.565, H*0.42)], fill=(255, 255, 255))
    elif scene == "answer":                    # saved photo safe in gallery
        phone(d, W*0.24, H*0.06, W*0.52, H*0.88)
        photo_in(d, W*0.285, H*0.16, W*0.43, H*0.48)
        d.ellipse([W*0.60, H*0.56, W*0.80, H*0.71], fill=(46, 125, 50))      # tick badge
        d.line([(W*0.645, H*0.635), (W*0.69, H*0.675), (W*0.755, H*0.595)], fill=(255, 255, 255), width=16)

    elif scene == "two-places":                # top-down runway: start -> board
        d.rectangle([W*0.30, 0, W*0.70, H], fill=(198, 110, 62))
        d.line([(W*0.30, 0), (W*0.30, H)], fill=(255, 255, 255), width=10)
        d.line([(W*0.70, 0), (W*0.70, H)], fill=(255, 255, 255), width=10)
        d.rectangle([W*0.30, H*0.06, W*0.70, H*0.13], fill=(245, 245, 245))   # takeoff board (top)
        d.rectangle([W*0.30, H*0.13, W*0.70, H*0.16], fill=(211, 47, 47))     # foul zone
        d.rectangle([W*0.30, H*0.86, W*0.70, H*0.90], fill=(255, 235, 59))    # start tape (bottom)
        footprint(im, W*0.44, H*0.74, angle=4, s=0.8)
        footprint(im, W*0.58, H*0.55, angle=-4, s=0.85)
        footprint(im, W*0.44, H*0.36, angle=4, s=0.9)
        d.line([(W*0.50, H*0.82), (W*0.50, H*0.20)], fill=(255, 255, 255), width=6)  # thin direction arrow
        d.polygon([(W*0.50, H*0.175), (W*0.465, H*0.225), (W*0.535, H*0.225)], fill=(255, 255, 255))
    elif scene == "sequence":                  # 3 frames: mark, runway, board
        for i in range(3):
            x = W*(0.04 + i*0.325)
            d.rounded_rectangle([x, H*0.22, x + W*0.29, H*0.78], radius=24, fill=(255, 248, 225))
            if i == 0:
                d.rectangle([x + 18, H*0.62, x + W*0.29 - 18, H*0.665], fill=(255, 235, 59))
                shoe(d, x + 34, H*0.615, s=0.62, color=(21, 101, 192))
            elif i == 1:
                d.rectangle([x + W*0.07, H*0.26, x + W*0.22, H*0.74], fill=(198, 110, 62))
                footprint(im, x + W*0.125, H*0.62, angle=4, s=0.55)
                footprint(im, x + W*0.175, H*0.42, angle=-4, s=0.6)
            else:
                d.rectangle([x + 14, H*0.58, x + W*0.29 - 14, H*0.74], fill=(198, 110, 62))
                d.rectangle([x + W*0.16, H*0.58, x + W*0.23, H*0.74], fill=(245, 245, 245))
                d.rectangle([x + W*0.23, H*0.58, x + W*0.29 - 14, H*0.74], fill=(237, 224, 200))
                shoe(d, x + 20, H*0.565, s=0.55, color=(21, 101, 192))
            if i < 2:
                d.polygon([(x + W*0.30, H*0.475), (x + W*0.325, H*0.50), (x + W*0.30, H*0.525)], fill=(255, 255, 255))
    elif scene in ("bicycle-gallery", "bicycle-saved", "bicycle-answer"):
        phone(d, W*0.24, H*0.06, W*0.52, H*0.88)
        if scene == "bicycle-saved":
            # Edited (cropped) photo saved back to gallery: crop is CONTAINED in the
            # photo frame (render big, centre-crop, paste) so wheels never overflow
            # the frame/phone. Green frame + tick = change saved.
            from PIL import ImageDraw as _ID
            fw, fh = int(W*0.43), int(H*0.42)
            tmp = Image.new("RGB", (int(fw*1.5), int(fh*1.5)))
            bicycle_photo(_ID.Draw(tmp), 0, 0, tmp.width, tmp.height)
            cx, cy = tmp.width//2, int(tmp.height*0.58)
            im.paste(tmp.crop((cx-fw//2, cy-fh//2, cx-fw//2+fw, cy-fh//2+fh)),
                     (int(W*0.285), int(H*0.13)))
            d = ImageDraw.Draw(im)
            d.rectangle([W*0.285, H*0.13, W*0.715, H*0.55], outline=(46, 125, 50), width=10)
            d.ellipse([W*0.635, H*0.155, W*0.705, H*0.215], fill=(46, 125, 50))  # saved tick
            d.line([(W*0.65, H*0.185), (W*0.665, H*0.198), (W*0.69, H*0.17)],
                   fill=(255, 255, 255), width=8)
        else:
            bicycle_photo(d, W*0.285, H*0.13, W*0.43, H*0.42)
        for r in range(2):
            for c in range(3):
                x, y = W*0.285 + c*W*0.155, H*(0.60 + r*0.17)
                d.rounded_rectangle([x, y, x + W*0.135, y + H*0.14], radius=12,
                                    fill=[(255, 183, 77), (129, 199, 132), (100, 181, 246)][(r + c) % 3])
        if scene == "bicycle-answer":
            d.ellipse([W*0.60, H*0.44, W*0.80, H*0.59], fill=(46, 125, 50))
            d.line([(W*0.645, H*0.515), (W*0.69, H*0.555), (W*0.755, H*0.475)], fill=(255, 255, 255), width=16)
    elif scene == "bicycle-editor":
        phone(d, W*0.24, H*0.06, W*0.52, H*0.88, screen=(38, 50, 64))
        bicycle_photo(d, W*0.30, H*0.15, W*0.40, H*0.40)
        # crop handles (corners + edge ticks), clearly an editor, not gallery
        for (hx, hy) in [(0.30, 0.15), (0.70, 0.15), (0.30, 0.55), (0.70, 0.55)]:
            d.rectangle([W*hx - 16, H*hy - 16, W*hx + 16, H*hy + 16], fill=(255, 255, 255), outline=(21, 101, 192), width=6)
        d.rectangle([W*0.30, H*0.15, W*0.70, H*0.55], outline=(255, 255, 255), width=5)
        for i in range(3):  # editor sliders
            y = H*(0.66 + i*0.09)
            d.line([(W*0.32, y), (W*0.68, y)], fill=(160, 180, 200), width=8)
            kx = W*(0.45 + i*0.08)
            d.ellipse([kx-20, y-20, kx+20, y+20], fill=(255, 213, 79))
    elif scene == "warmup":
        d.rectangle([0, H*0.72, W, H], fill=(120, 170, 90))
        runner(d, W*0.46, H*0.66, s=0.95, color=(27, 94, 32))
        d.ellipse([W*0.72, H*0.10, W*0.90, H*0.26], fill=(255, 213, 79))
    elif scene == "cache":
        d.rounded_rectangle([W*0.10, H*0.18, W*0.90, H*0.82], radius=28, fill=(255, 255, 255))
        d.rectangle([W*0.10, H*0.18, W*0.90, H*0.30], fill=(69, 39, 160))
        for i, col in enumerate([(239, 83, 80), (255, 213, 79), (102, 187, 106)]):
            d.ellipse([W*(0.15 + i*0.07), H*0.215, W*(0.19 + i*0.07), H*0.26], fill=col)
        photo_in(d, W*0.18, H*0.38, W*0.64, H*0.34)
    elif scene == "log":
        d.rounded_rectangle([W*0.20, H*0.10, W*0.80, H*0.90], radius=24, fill=(255, 248, 225))
        for i in range(6):
            y = H*(0.24 + i*0.10)
            d.line([(W*0.30, y), (W*0.70, y)], fill=(180, 160, 130), width=7)
            if i < 4:
                d.line([(W*0.235, y), (W*0.26, y + 22), (W*0.29, y - 26)], fill=(46, 125, 50), width=11)
        d.polygon([(W*0.72, H*0.78), (W*0.86, H*0.62), (W*0.90, H*0.66), (W*0.76, H*0.82)], fill=(255, 167, 38))
    elif scene == "dns":
        d.ellipse([W*0.10, H*0.22, W*0.52, H*0.62], fill=(100, 181, 246))    # globe
        d.arc([W*0.10, H*0.22, W*0.52, H*0.62], 0, 360, fill=(21, 101, 192), width=8)
        d.line([(W*0.10, H*0.42), (W*0.52, H*0.42)], fill=(21, 101, 192), width=6)
        d.ellipse([W*0.20, H*0.22, W*0.42, H*0.62], outline=(21, 101, 192), width=6)
        d.rounded_rectangle([W*0.62, H*0.26, W*0.92, H*0.66], radius=18, fill=(38, 50, 64))  # server
        for i in range(3):
            y = H*(0.33 + i*0.11)
            d.line([(W*0.67, y), (W*0.87, y)], fill=(129, 199, 132), width=8)
        for i in range(3):
            d.ellipse([W*(0.54 + i*0.035), H*0.43, W*(0.565 + i*0.035), H*0.465], fill=(255, 255, 255))
    elif scene == "prep":
        d.rectangle([W*0.15, H*0.45, W*0.85, H], fill=(198, 110, 62))
        d.rectangle([W*0.55, H*0.45, W*0.72, H], fill=(245, 245, 245))
        d.rectangle([W*0.78, H*0.45, W, H], fill=(237, 224, 200))
        d.rounded_rectangle([W*0.28, H*0.08, W*0.72, H*0.40], radius=22, fill=(255, 248, 225))
        for i in range(3):
            y = H*(0.16 + i*0.09)
            d.line([(W*0.38, y), (W*0.66, y)], fill=(180, 160, 130), width=7)
            d.line([(W*0.315, y), (W*0.34, y + 20), (W*0.37, y - 24)], fill=(46, 125, 50), width=10)
    else:                                      # clean generic diagram, no text
        d.ellipse([W*0.28, H*0.18, W*0.72, H*0.58], fill=(255, 255, 255))
        d.polygon([(W*0.20, H*0.85), (W*0.50, H*0.55), (W*0.80, H*0.85)], fill=(255, 255, 255))
    return im

def photo_image(scene):
    """Load AI photo, crop to target ratio (keeping subject), resize max 720 wide."""
    from PIL import Image
    fname, top_frac, tw, th = PHOTOS[scene]
    im = Image.open(ROOT / "assets-src" / fname).convert("RGB")
    crop_h = int(im.width * th / tw)
    top = min(int(im.height * top_frac), im.height - crop_h)
    return im.crop((0, top, im.width, top + crop_h)).resize((tw, th), Image.LANCZOS)

def rhythm_steps_image():
    """Stack 3 AI step moments. Crop each 1920x1280 frame to panel ratio
    keeping BOTH shoes fully inside (shoes sit x 15-64%, y ..89% in sources)."""
    from PIL import Image
    panel_h = (STEP_H - 12) // 3
    out = Image.new("RGB", (STEP_W, STEP_H), (20, 32, 43))
    for k, f in enumerate(STEP_PHOTOS):
        im = Image.open(ROOT / "assets-src" / f).convert("RGB")
        crop_h = int(im.width * panel_h / STEP_W)          # ~1096 of 1280
        top = min(70, im.height - crop_h)                  # keep shoes (bottom ~89%)
        panel = im.crop((0, top, im.width, top + crop_h)).resize((STEP_W, panel_h), Image.LANCZOS)
        out.paste(panel, (0, k * (panel_h + 6)))
    return out

def page_image_name(scene, i):
    return f"page-{i}.jpg" if scene in PHOTOS or scene == "photo-rhythm-steps" else f"page-{i}.png"

def page_image_size(scene):
    if scene == "photo-rhythm-steps": return (STEP_W, STEP_H)
    return (PHOTOS[scene][2], PHOTOS[scene][3]) if scene in PHOTOS else (SCENE_W, SCENE_H)

def make_images(story, img_dir):
    from PIL import Image
    img_dir.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(story["pages"], 1):
        if p["scene"] == "photo-rhythm-steps":
            rhythm_steps_image().save(img_dir / f"page-{i}.jpg", quality=82)
        elif p["scene"] in PHOTOS:
            photo_image(p["scene"]).save(img_dir / f"page-{i}.jpg", quality=82)
        else:
            draw_scene(story, p["scene"]).save(img_dir / f"page-{i}.png")
    # poster 960x1280 (3:4), no burned-in title: cover photo if present, else scene art
    first = story["pages"][0]["scene"]
    if first in PHOTOS:
        im = Image.open(ROOT / "assets-src" / PHOTOS[first][0]).convert("RGB")
        crop_h = int(im.width * 1280 / 960)
        top = min(int(im.height * 0.09), im.height - crop_h)
        im.crop((0, top, im.width, top + crop_h)).resize((960, 1280), Image.LANCZOS)\
            .save(img_dir / "poster.jpg", quality=82)
    else:
        cover = draw_scene(story, first).resize((1152, 1280), Image.LANCZOS)
        cover.crop((96, 0, 1056, 1280)).save(img_dir / "poster.jpg", quality=82)

def make_logo(img_dir):
    from PIL import Image, ImageDraw, ImageFont
    img_dir.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (512, 512), (255, 122, 26)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([36, 36, 476, 476], radius=90, fill=(255, 255, 255))
    f = None
    for c in ("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",):
        if os.path.exists(c): f = ImageFont.truetype(c, 190)
    f = f or font(190)
    t = "फि"; w = d.textlength(t, font=f)
    d.text(((512 - w) / 2, 120), t, font=f, fill=(230, 81, 0))
    im.save(img_dir / "logo.png")

# ---------- pages ----------
def story_html(story, all_stories=()):
    slug = story["slug"]; url = f"{BASE_URL}/stories/{slug}/"
    pages = []
    for i, p in enumerate(story["pages"]):
        chips = "".join(
            f'<span class="chip chip-{html.escape(l.get("pos", "tc"))}">{html.escape(l["text"])}</span>'
            for l in p.get("labels", []))
        body = f"<p>{html.escape(p['body'])}</p>" if p.get("body") else ""
        pages.append(f"""
    <amp-story-page id="page-{i+1}">
      <amp-story-grid-layer template="fill" class="page"><div class="page-inner">
        <div class="scene-wrap">
          <amp-img src="../../assets/{slug}/{page_image_name(p['scene'], i+1)}" width="{page_image_size(p['scene'])[0]}" height="{page_image_size(p['scene'])[1]}" layout="fill" alt="{html.escape(story['topic'])}"></amp-img>
          {chips}
        </div>
        <div class="panel">
          <h1>{html.escape(p['heading'])}</h1>
          {body}
        </div>
      </div></amp-story-grid-layer>
    </amp-story-page>""")
    others=[o for o in all_stories if o["slug"]!=slug]
    related=sorted([o for o in others if o["category"]==story["category"]],key=lambda o:o.get("_date",""),reverse=True)+sorted([o for o in others if o["category"]!=story["category"]],key=lambda o:o.get("_date",""),reverse=True)
    nxt=related[0] if related else None
    out_url=f"{BASE_URL}/stories/{nxt['slug']}/" if nxt else f"{BASE_URL}/"
    out_text=f"अगली story: {nxt['title']} →" if nxt else "और स्टोरी देखो"
    pages[-1]=pages[-1].replace("</amp-story-page>", f'<amp-story-page-outlink layout="nodisplay"><a href="{out_url}" title="{html.escape(nxt["title"]) if nxt else PUBLISHER}">{out_text}</a></amp-story-page-outlink></amp-story-page>')
    comps=[{"type":"heading","text":"और स्टोरी देखो"}]
    for o in related[:4]:
        comps.append({"type":"small","title":o["title"],"url":f"{BASE_URL}/stories/{o['slug']}/","image":f"{BASE_URL}/assets/{o['slug']}/poster.jpg"})
    from urllib.parse import quote as _q
    _blog = ("https://fit-aur-tech-hindi.blogspot.com/search?q=" + _q(story["article"]["title"])) if isinstance(story.get("article"), dict) and story["article"].get("title") else "https://fit-aur-tech-hindi.blogspot.com/"
    comps.append({"type":"cta-link","links":[{"text":"पूरा लेख पढ़ें","url":_blog},{"text":"सभी स्टोरी — होमपेज","url":f"{BASE_URL}/"}]})
    bookend=json.dumps({"bookendVersion":"v1.0","shareProviders":["whatsapp","twitter","email"],"components":comps},ensure_ascii=False)
    desc = story.get("description") or (story["pages"][0].get("body","") if story.get("pages") else "")
    desc = (desc or story["title"])[:160]
    poster = f"{BASE_URL}/assets/{slug}/poster.jpg"
    date_pub = story.get("_date","")
    ld = {"@context":"https://schema.org","@type":"Article","headline":story["title"],
          "description":desc,"inLanguage":"hi","image":[poster],
          "mainEntityOfPage":{"@type":"WebPage","@id":url},
          "author":{"@type":"Organization","name":PUBLISHER,"url":BASE_URL+"/"},
          "publisher":{"@type":"Organization","name":PUBLISHER,
                       "logo":{"@type":"ImageObject","url":f"{BASE_URL}/assets/logo.png"}}}
    if len(date_pub)==10 and date_pub[4]=="-":
        ld["datePublished"]=date_pub; ld["dateModified"]=date_pub
    return f"""<!doctype html>
<html amp lang="hi">
<head>
<meta charset="utf-8">
<script async src="https://cdn.ampproject.org/v0.js"></script>
<script async custom-element="amp-story" src="https://cdn.ampproject.org/v0/amp-story-1.0.js"></script>
<title>{html.escape(story['title'])} | {PUBLISHER}</title>
<link rel="canonical" href="{url}">
<meta name="viewport" content="width=device-width,minimum-scale=1,initial-scale=1">
<meta name="description" content="{html.escape(desc)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{PUBLISHER}">
<meta property="og:locale" content="hi_IN">
<meta property="og:title" content="{html.escape(story['title'])}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{poster}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(story['title'])}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{poster}">
<style amp-boilerplate>body{{-webkit-animation:-amp-start 8s steps(1,end) 0s 1 normal both;-moz-animation:-amp-start 8s steps(1,end) 0s 1 normal both;-ms-animation:-amp-start 8s steps(1,end) 0s 1 normal both;animation:-amp-start 8s steps(1,end) 0s 1 normal both}}@-webkit-keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}@-moz-keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}@-ms-keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}@-o-keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}@keyframes -amp-start{{from{{visibility:hidden}}to{{visibility:visible}}}}</style>
<noscript><style amp-boilerplate>body{{-webkit-animation:none;-moz-animation:none;-ms-animation:none;animation:none}}</style></noscript>
<style amp-custom>
amp-story{{font-family:'Noto Sans Devanagari',system-ui,sans-serif}}
amp-story-page{{background:{PANEL}}}
.page{{padding:0}}.page-inner{{display:flex;flex-direction:column;height:100%;width:100%}}
amp-img img{{object-fit:cover}}
.panel{{background:{PANEL};color:#fff;padding:20px 24px 52px;flex:0 0 auto;box-sizing:border-box;width:100%}}
h1{{font-size:28px;line-height:1.4;margin:0 0 10px}}
p{{font-size:19px;line-height:1.6;margin:0}}
.scene-wrap{{position:relative;flex:1 1 auto;min-height:0;width:100%;overflow:hidden;background:#0d1822}}
.chip{{position:absolute;background:rgba(20,32,43,.88);color:#fff;font-size:17px;font-weight:700;padding:7px 14px;border-radius:999px;white-space:nowrap}}
.chip-tc{{top:14px;left:50%;transform:translateX(-50%)}}
.chip-bc{{bottom:14px;left:50%;transform:translateX(-50%)}}
.chip-tl{{top:14px;left:14px}} .chip-tr{{top:14px;right:14px}}
.chip-bl{{bottom:14px;left:14px}} .chip-br{{bottom:14px;right:14px}}
.chip-marker{{top:56%;right:15%}}
.chip-marker:after{{content:"";position:absolute;right:-16px;top:60%;border:8px solid transparent;border-left-color:rgba(20,32,43,.88)}}
</style>
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
</head>
<body>
<amp-story standalone title="{html.escape(story['title'])}" publisher="{PUBLISHER}"
  publisher-logo-src="{BASE_URL}/assets/logo.png"
  poster-portrait-src="{BASE_URL}/assets/{slug}/poster.jpg">
{''.join(pages)}
<amp-story-bookend layout="nodisplay"><script type="application/json">{bookend}</script></amp-story-bookend>
</amp-story>
</body>
</html>
"""

def build(preview_all=False, out=None):
    site = Path(out) if out else SITE
    registry = json.loads((ROOT / "content/published.json").read_text(encoding="utf-8")) \
        if (ROOT / "content/published.json").exists() else []
    stories = []
    for entry in registry:
        s = json.loads((ROOT / "content/stories" / f"{entry['id']}.json").read_text(encoding="utf-8"))
        s["_date"] = entry["date"]; stories.append(s)
    if preview_all:  # local preview only; never changes registry/queue
        for q in sorted((ROOT / "content/queue").glob("*.json")):
            s = json.loads(q.read_text(encoding="utf-8")); s["_date"] = "preview"; stories.append(s)
    for s in stories:
        errs = validate(s)
        if errs: print(f"WARNING {s['id']}: {'; '.join(errs)}")
    if site.exists(): shutil.rmtree(site)
    (site / "assets").mkdir(parents=True)
    feed = [blogger_item(s, BASE_URL) for s in stories
            if s["_date"] != "preview" and not editorial_errors(s, s["_date"])]
    (site / "blogger-feed.json").write_text(
        json.dumps(feed, ensure_ascii=False), encoding="utf-8")
    make_logo(site / "assets")
    stories.sort(key=lambda s:(s['_date']=='preview', s['_date']), reverse=True)
    cards = []
    for s in stories:
        make_images(s, site / "assets" / s["slug"])
        d = site / "stories" / s["slug"]; d.mkdir(parents=True)
        (d / "index.html").write_text(story_html(s, stories), encoding="utf-8")
        cards.append(f"""<a class="card" href="stories/{s['slug']}/"><img src="assets/{s['slug']}/poster.jpg" alt="{html.escape(s['title'])}" width="960" height="1280"><span>{html.escape(s['title'])}</span></a>""")
    def page(title, heading, sub, card_list, prefix="", extra="", path="/", desc="फिटनेस और कंप्यूटर साइंस पर रोज़ एक सरल हिंदी Web Story — दौड़, वार्म-अप, लंबी कूद, RAM, कैश और DNS जैसी बातें 1 मिनट में।"):
        return f"""<!doctype html><html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{BASE_URL}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{PUBLISHER}">
<meta property="og:locale" content="hi_IN">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{BASE_URL}{path}">
<meta property="og:image" content="{BASE_URL}/assets/logo.png">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebSite","name":"{PUBLISHER}","url":"{BASE_URL}/","inLanguage":"hi"}}</script>
<style>body{{font-family:'Noto Sans Devanagari',system-ui,sans-serif;margin:0;background:#fff8f0;color:#263238}}header{{padding:28px 20px 8px;text-align:center}}h1{{margin:0;font-size:32px}}p{{color:#546e7a}}.cats{{display:flex;gap:14px;justify-content:center;padding:16px;flex-wrap:wrap}}.cats a{{background:#e65100;color:#fff;text-decoration:none;font-weight:800;font-size:20px;padding:14px 30px;border-radius:999px}}.cats a.tech{{background:#1565c0}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:16px;padding:20px;max-width:900px;margin:auto}}.card{{background:#fff;border-radius:18px;overflow:hidden;text-decoration:none;color:#263238;box-shadow:0 4px 18px rgba(0,0,0,.12)}}.card img{{width:100%;height:auto;display:block}}.card span{{display:block;padding:12px;font-weight:700;line-height:1.45}}footer{{text-align:center;padding:18px;color:#78909c}}.hero{{max-width:520px;margin:10px auto;padding:0 20px}}.hero .card span{{font-size:24px}}.badge{{display:inline-block;background:#2e7d32;color:#fff;font-weight:800;border-radius:999px;padding:6px 16px;margin:0 0 10px}}h2{{text-align:center;margin:26px 0 0}}</style></head>
<body><header><h1>{heading}</h1><p>{sub}</p></header>
<nav class="cats"><a href="{prefix}fitness/">फिटनेस</a><a class="tech" href="{prefix}computer-science/">कंप्यूटर साइंस</a></nav>
{extra}{('<main class="grid">' + ''.join(card_list) + '</main>') if card_list else ('' if extra else '<main class="grid"><p>पहली स्टोरी जल्द आ रही है।</p></main>')}
<footer>{PUBLISHER} — हर story official source से जाँचकर, रोज़ शाम 7 बजे नई story · <a href="https://fit-aur-tech-hindi.blogspot.com/">ब्लॉग पढ़ें</a></footer><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "4e89e1b7c8324e2080f42ede7b7813e6"}}'></script></body></html>"""
    def card(s, prefix=""):
        return f'<a class="card" href="{prefix}stories/{s["slug"]}/"><img src="{prefix}assets/{s["slug"]}/poster.jpg" alt="{html.escape(s["title"])}" width="960" height="1280"><span>{html.escape(s["title"])}</span></a>'
    extra=""
    if stories:
        extra=f'<section class="hero"><span class="badge">नई स्टोरी</span>{card(stories[0])}</section>'
        for cat,label in (("fitness","फिटनेस"),("computer-science","कंप्यूटर साइंस")):
            cs=[card(s) for s in stories[1:] if s["category"]==cat]
            if cs: extra+=f'<h2>{label}</h2><div class="grid">{"".join(cs)}</div>'
    queue=sorted((ROOT / "content/queue").glob("*.json"))
    if queue and not preview_all:
        try:
            nxtq=json.loads(queue[0].read_text(encoding="utf-8"))
            extra+=f'<p style="text-align:center;font-weight:700">अगली story शाम 7 बजे: {html.escape(nxtq["title"])}</p>'
        except Exception: pass
    today=stories[0]["title"] if stories else ""
    (site / "index.html").write_text(page("Fit Aur Tech Hindi — रोज़ एक हिंदी फिटनेस/टेक Story",
        "रोज़ 1 मिनट में फिटनेस और कंप्यूटर की एक बात, सरल हिंदी में",
        f"आज की story: {html.escape(today)} 👇 टैप करके पढ़ो" if today else "रोज़ शाम 7 बजे एक नई हिंदी स्टोरी",
        [], extra=extra), encoding="utf-8")
    for cat, label in (("fitness", "फिटनेस"), ("computer-science", "कंप्यूटर साइंस")):
        cat_cards = [f"""<a class="card" href="../stories/{s['slug']}/"><img src="../assets/{s['slug']}/poster.jpg" alt="{html.escape(s['title'])}" width="960" height="1280"><span>{html.escape(s['title'])}</span></a>"""
                     for s in stories if s["category"] == cat]
        d = site / cat; d.mkdir(exist_ok=True)
        cat_desc = ("दौड़, वार्म-अप, लंबी कूद और वर्कआउट पर सरल हिंदी Web Stories — रोज़ शाम 7 बजे नई story।"
                    if cat=="fitness" else
                    "RAM, स्टोरेज, ब्राउज़र कैश और DNS जैसी कंप्यूटर बातें सरल हिंदी Web Stories में — रोज़ शाम 7 बजे नई story।")
        (d / "index.html").write_text(page(f"{label} की हिंदी Web Stories | {PUBLISHER}", label, f"{label} की हिंदी Web Stories", cat_cards, prefix="../", path=f"/{cat}/", desc=cat_desc), encoding="utf-8")
    latest = max([s["_date"] for s in stories if s["_date"] != "preview"], default="")
    lm = f"<lastmod>{latest}</lastmod>" if latest else ""
    urls = [f"<url><loc>{BASE_URL}/</loc>{lm}</url>", f"<url><loc>{BASE_URL}/fitness/</loc>{lm}</url>",
            f"<url><loc>{BASE_URL}/computer-science/</loc>{lm}</url>"] + [
        f"<url><loc>{BASE_URL}/stories/{s['slug']}/</loc><lastmod>{s['_date']}</lastmod>"
        f"<image:image><image:loc>{BASE_URL}/assets/{s['slug']}/poster.jpg</image:loc>"
        f"<image:title>{html.escape(s['title'])}</image:title></image:image></url>"
        for s in stories if s["_date"] != "preview"]
    (site / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + "".join(urls) + "</urlset>\n", encoding="utf-8")
    (site / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    (site / ".nojekyll").write_text("", encoding="utf-8")
    (site / "googleb23e261f5af81397.html").write_text("google-site-verification: googleb23e261f5af81397.html", encoding="utf-8")
    print(f"built {len(stories)} stories -> {site}")
    return stories

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview-all", action="store_true", help="also render queued stories (local preview)")
    ap.add_argument("--out", default=None, help="output dir (default site/)")
    a = ap.parse_args()
    build(preview_all=a.preview_all, out=a.out)

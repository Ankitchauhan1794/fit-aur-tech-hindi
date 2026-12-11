# Reference sheet — 02 RAM और स्टोरेज

| पन्ना | कौन सा दावा है | दावे का सीधा स्रोत | क्या दिखाना है | तस्वीर अपनी है या लाइसेंस |
|---|---|---|---|---|
| 1 | 8 GB RAM और 128 GB स्टोरेज अलग काम के हैं | https://support.google.com/android/answer/7431795?hl=en-IN | AI कवर: फोन में desk बनाम shelves, 8/128 HTML chips | AI-generated image, कोई text नहीं |
| 2 | सेव फोटो स्टोरेज में रहती है | वही (storage = फोटो/फाइलें) | AI गैलरी में नीली साइकिल की सेव फोटो | AI-generated image, कोई निजी फोटो नहीं |
| 3 | एडिटर चलाने/काम में RAM इस्तेमाल होती है | वही (memory = ऐप चलाना) | वही नीली साइकिल एडिटर में, crop frame + sliders | AI-generated image, notifications नहीं |
| 4 | सेव की गई फोटो स्टोरेज में रहती है | वही | संपादित साइकिल फोटो + हरा टिक | AI-generated image |
| 5 | सवाल: रीस्टार्ट के बाद सेव फोटो कहाँ? | वही | सेव वाली AI image फिर से, सवाल कैप्शन में | AI-generated image |
| 6 | उत्तर: स्टोरेज में, गैलरी से फिर देख सकते हो | वही | गैलरी वाली AI image फिर से | AI-generated image |

## Technique references (सिर्फ़ समझाने की विधि, content copy नहीं)
- Branch Education — "How does Computer Memory Work?"
  https://www.youtube.com/watch?v=7J7X7aZvMXQ
  DRAM बनाम SSD; game load होना = data का SSD से DRAM में जाना।
  सीख: अदृश्य प्रक्रिया को एक परिचित वस्तु के एक जगह से दूसरी जगह जाने से दिखाओ।
- Branch Education — cache / memory / storage hierarchy
  https://www.youtube.com/watch?v=TfhL5kBiQVI
  सीख: पहले रोज़मर्रा की visual analogy, फिर अंदर zoom करके असली प्रक्रिया।
- हमारी story में प्रयोग: एक ही फोन, एक ही नीली साइकिल फोटो — गैलरी (स्टोरेज) →
  एडिटर (RAM में काम) → सेव (वापस स्टोरेज)। अपनी स्क्रीन, अपने visuals;
  वीडियो की स्क्रीन/चित्र/शब्द copy नहीं किए।

## v6 visual change (2026-12-12)
- User rejected the drawn version; all 6 pages now use AI-generated images
  (assets-src/ram-cover/gallery/editor/saved.webp), no text inside images,
  Hindi only in the HTML panel below. Headings/captions unchanged.

## v7 visual change (2026-12-12) — ChatGPT images, one chat rule
- User rejected v6 images; ram-cover/gallery/editor/saved.webp regenerated in
  ChatGPT with detailed prompts (same phone, same blue bicycle, empty dark
  bottom for Hindi panel, no text/logos in image).
- Single dedicated ChatGPT chat for ALL Web Story images:
  https://chatgpt.com/c/6b1c438d-04dc-83ec-ae7f-a6b64072fc6d
  User rule: never create another chat for story image generation.
- Gallery crop top_frac 0.0 so phone top is not cut. check.py OK,
  AMP validator PASS, 360x800 screenshots v7-ram-page1..6 + contact sheet.

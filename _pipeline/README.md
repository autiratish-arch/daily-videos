# Daily video pipeline

**Daily mode (default since 31-Dec-2026): brain-health EDUCATION videos, not product ads.**
Every day a different brain-health topic/angle (sleep, food, movement, focus tricks, memory techniques, stress, hydration, learning,
brain facts, myths, tiny stories, morning/evening routines). No product, no bottle, no ingredients pitch.
The ONLY thing common to every video is the fixed ending: voice "Want more brain tips? Check the description and bio, for more info."
+ button "Check description & bio" (built into film_edu.html, added automatically).
Script = `--script today.json` with a `scenes` list (3-5 scenes), see `example_edu.json`. Each scene: id, line (voice), t (1-3 headline
lines), w (first spoken word for each headline line, in order), optional top (headline y, default 230), code (JS returning SVG 1080x1920;
H helpers incl. brain(x,y,scale,t,glow,dull), wt(sceneId,word), spring, out, io, cl, lerp, mix, tint, qmark, cloud, R, ACC, DEEP, OK, INK, TH).

Builds one product short per day in two formats (9:16 and 16:9).
Every date gets a different hook script, colour theme, font pair, background pattern and title.

Product: **Getphytomem One** (affiliate, brain-health supplement). The voice never says the product name.
CTA: "check the link in the description, or in bio".

## Run (one day)
```bash
cd _pipeline
MODELS=$HOME/models bash setup.sh          # once per fresh session
MODELS=$HOME/models python3 make.py --date YYYY-MM-DD
# -> /tmp/dailyvid/YYYY-MM-DD/result.json  (title + both mp4 paths)
```
`--probe` renders only preview contact sheets.

## Publish
1. Copy both MP4s to `getphytomemone/` in this repo, commit, push to `main`.
2. Public download link = `https://raw.githubusercontent.com/autiratish-arch/daily-videos/main/getphytomemone/<file>`
3. Add one row per format to the n8n data table through the n8n workflow **"Video Link to Data Table"** (id `y4gpKVi4YnKSZbxdcwhgR`, webhook body):
   `{"table_id":"Hz01Ad777aBBwy7X","product":"Getphytomem One (9:16) - <title>","link":"<raw link>"}`

## Files
- `make.py`: plan (script/theme/title from the date), TTS (Kokoro am_michael), word timing (sherpa zipformer), render both formats, music + SFX mix.
- `film_tpl.html`: the seek(t) film, driven by `CFG` (theme, fonts, hook/problem/fog scenes, format).
- `render.py`: Playwright frame renderer + ffmpeg motion-blur encode.
- `bottle_hd.png`, `fonts/`: assets.

## Content guide (from the product's sales page / presentation, 31-Dec-2026)
Use these ideas to vary the scripts. Facts below are what the seller states; keep the wording soft ("made with", "comes with", "designed for").

**Safe to use**
- Tagline idea: "Clarity. Memory. Confidence."
- 10-in-1 formula, gentle easy-to-take tablets, one a day. Non-GMO, stimulant-free.
- Ingredient origins (story/education angle, origin only, no health claims):
  - Persian saffron (Crocus sativus)
  - Japanese sea kelp (fucoxanthin, fucoidan)
  - Olive leaf (oleuropein)
  - Ceylon cinnamon bark
  - Banaba leaf, kudzu flower, berberine
  - Sicilian red orange (Morosil) from Moro oranges grown in volcanic soil at the base of Mount Etna
- Bonus angle: comes with 3 free guides: "The Memory Shield Diet", "The 5-Minute Brain Reboot" (a daily morning routine), "The Caregiver's Survival Guide".
- Only sold on its own website (not in stores). 60-day money-back guarantee.
- Caregiver angle: a family member looking for daily brain-health support for a parent.

**Never use** (disease or unproven claims, ad-policy risk)
- "Type 3 Diabetes", "microplastics" / "Plastic Stranglehold", "repairs damage", "reverses memory loss", "awakens dormant neurons".
- Any percentage or study claim (e.g. "40%", "20%", university study claims).
- The customer testimonials or the "prosecutor" story. They are not verifiable.
- Prices, "limited supply" or countdown urgency, and income claims.
- The words cure, treat, prevent, disease, diagnose.

## Platform rules (YouTube / Google, Facebook, Instagram) - follow every day
- **Meta (Facebook + Instagram) personal attributes:** never say or imply that the viewer has a health condition. Do not use "you/your" together with a memory, focus or brain problem.
  - Bad: "Do you forget things?", "Your brain fog...", "Struggling with your memory?"
  - Good: "We have all walked into a room and forgot why.", "Brain fog can make simple days feel hard.", "Keys go missing again."
- **No negative self-perception:** no shaming, no "you're getting old", no scary before/after.
- **No medical claims:** never say a disease name, or cure, treat, prevent, reverse, heal or diagnose. Only "made to support memory, focus and clarity". No study numbers. No fake or unverifiable testimonials or doctors.
- **No misleading urgency or prices:** no "only today", countdowns, prices or income claims.
- **Titles follow the same rules:** use universal or third-person wording, not "you/your + problem".
- **Ads:** Meta requires supplement ads to target ages 18+. Google healthcare policies apply to YouTube ads.

## Voices (10-day cycle)
Voice-over uses the 10 affiliate voices from the private repo `autiratish-arch/apni-awaaz` (`affiliate-voices/*.wav`), cloned with Chatterbox (`tts_cb.py`, exaggeration 0.5, cfg 0.3, atempo 1.1).
Order: Aoede, Callirrhoe, Charon, Fenrir, Gacrux, Kore, Leda, Orus, Puck, Zephyr - one per day by date, then the cycle repeats.
Run with `VOICES_DIR=/home/claude/apni-awaaz/affiliate-voices CB_PY=$HOME/cbv/bin/python`. If Chatterbox fails, make.py falls back to Kokoro am_michael and logs `VOICE kokoro:am_michael`.

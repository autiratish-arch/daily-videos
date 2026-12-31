# Daily video pipeline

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

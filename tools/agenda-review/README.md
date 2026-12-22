# Review the weekly planner

From the repository root, run the disposable API fixture in one shell. It listens on loopback, reads the repository’s translation dictionaries, and resets all example data on restart.

```sh
python3 tools/agenda-review/fixture.py
```

In a second shell, run the actual production UI against the fixture:

```sh
cd planner.ui
npm ci
NEXT_PUBLIC_API_URL=http://127.0.0.1:5010/api npm run build
npm start -- --hostname 127.0.0.1 --port 3000
```

Open **http://127.0.0.1:3000/**. Select **Herbarium** to try a goal with exactly two leaf plans. Open **Progress report** after completing one. For the real API and PostgreSQL, use the root README’s Docker Compose setup.

## Browser checks and recording

Install Python Playwright in an isolated environment and run `python -m playwright install chromium ffmpeg`. Video assembly also requires the system FFmpeg CLI. Optionally set `CHROMIUM_PATH` to an installed Chromium executable. Run the following from the repository root with the preview running:

```sh
python tools/agenda-review/check.py
```

After independent review, check out the exact approved SHA, rebuild, and restart the fixture before capturing. Record the SHA and the Chromium version printed by the script alongside the deliverable.

```sh
git rev-parse HEAD
python tools/agenda-review/capture.py --out captures --video
```

This captures the actual Persian mobile and English desktop UI with synthetic records. The desktop recording completes one task and shows the week updating. FFmpeg combines nine seconds of each viewport into `captures/agenda-review.mp4`. Omit `--video` for the three PNGs alone.

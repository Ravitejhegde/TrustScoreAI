<div align="center">

# TrustScoreAI

**An image authenticity check that shows its working.**
Upload a picture, get a 0 to 100 trust score, a risk level, the exact reasons behind it and a PDF report.

[![CI](https://github.com/Ravitejhegde/TrustScoreAI/actions/workflows/ci.yml/badge.svg)](https://github.com/Ravitejhegde/TrustScoreAI/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)

[**Project page**](https://ravitejhegde.github.io/TrustScoreAI/) · [Next version: TrustScoreAI v2](https://github.com/Ravitejhegde/TrustScoreAI-version2)

</div>

![TrustScoreAI result: a trust score of 30 out of 100, labelled Suspicious, with four reasons and three indicators](docs/assets/app-result.jpg)

## What it does

You upload an image in the React app. The FastAPI backend runs ten checks on it. Seven of them feed the score, and it returns:

- a **trust score** from 0 to 100,
- a **risk level** (Safe, Uncertain or Suspicious),
- the **reasons** that lowered the score and the **indicators** found,
- a one-page **PDF report** you can download.

## What this is, and what it is not

This is a screening aid built from classic image-forensics techniques and simple rules. **It is not a trained AI model**, and the name should not suggest more than that.

- A low score means "look closer", not "this is fake". A high score does not prove an image is real.
- The thresholds were set by hand and have not been tuned on a labelled dataset.
- The face check adds suspicion to any picture with no face in it, so landscapes, animals and objects are penalised.
- The ELA check uses the single largest pixel difference after a re-save, which is a blunt measure: detailed or noisy images can cross the threshold on their own.
- Three of the ten checks (EXIF metadata, noise and the heuristic roll-up) are computed on every image but do not change the score or the API response yet.

Trained detection and a proper confidence model are the point of [TrustScoreAI v2](https://github.com/Ravitejhegde/TrustScoreAI-version2).

## The ten checks

| # | Check | What it measures | In the score? |
|---|-------|------------------|---------------|
| 1 | Metadata | EXIF tags: camera, software, GPS (exifread) | no, recorded only |
| 2 | Validation | extension against the real format, file size up to 20 MB, resolution (Pillow) | yes, format only |
| 3 | Error level (ELA) | largest difference after a JPEG re-save at quality 90 (Pillow) | yes |
| 4 | Noise | standard deviation of grey levels (OpenCV) | no, feeds the roll-up |
| 5 | Lighting | brightness and contrast of the whole image (OpenCV) | yes |
| 6 | Repeated patterns | ORB feature points matched against themselves, to spot copied regions (OpenCV) | yes |
| 7 | Texture | variance of the Laplacian; very low means over-smooth (OpenCV) | yes |
| 8 | Background | density of Canny edges; too smooth or too busy (OpenCV) | yes |
| 9 | Faces | Haar-cascade face count: none, or more than three (OpenCV) | yes |
| 10 | AI probability | a point-sum of the flags above, from 0 to 100 | no, not used or returned yet |

### How the score is built

The score starts at 100 and loses points for each check that fires:

| Check | Fires when | Points off |
|-------|-----------|-----------|
| Format | the extension does not match the real format | 20 |
| ELA | the largest difference is above 40 | 30 |
| Lighting | very bright, very dark or low contrast | 10 |
| Repeated patterns | more than 10 duplicate feature matches | 10 |
| Texture | over-smooth surface | 10 |
| Background | unusually smooth or unusually busy | 10 |
| Faces | no face found, or more than three | 10 |

| Score | Risk level |
|-------|-----------|
| 80 to 100 | Safe |
| 50 to 79 | Uncertain |
| below 50 | Suspicious |

## Architecture

```mermaid
flowchart LR
    UI["React 19 + Vite<br/>upload, preview, history"] -- "POST /analyze" --> API["FastAPI"]
    UI -- "POST /download-report" --> API
    API --> P["analysis_pipeline<br/>ten checks"]
    P --> F["results_formatter<br/>score and risk level"]
    F --> API
    API --> R["ReportLab<br/>PDF report"]
```

Each upload is saved under a random name, analysed and deleted straight away, even if the analysis fails.

## Run it

You need Python 3.12 or newer and Node 20.19+ or 22.12+.

```bash
git clone https://github.com/Ravitejhegde/TrustScoreAI
cd TrustScoreAI

# backend, on http://127.0.0.1:8000
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --port 8000

# frontend, in a second terminal
cd frontend
npm ci
npm run dev
```

Open **http://localhost:5173**. Use `localhost`, not `127.0.0.1`: the API only allows that origin through CORS.

### API

| Method | Path | Body | Returns |
|--------|------|------|---------|
| `POST` | `/analyze` | multipart form, field `image` | `trust_score`, `risk_level`, `reasons`, `indicators` |
| `POST` | `/download-report` | multipart form, field `image` | a PDF report |

```bash
curl -F "image=@backend/samples/image.jpeg" http://127.0.0.1:8000/analyze
```

Interactive docs are at `http://127.0.0.1:8000/docs` while the backend runs.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest -q
```

The 14 tests cover the API end to end on the sample images, every engine on small synthetic images, and the scoring rules. CI runs them on Python 3.12 and 3.13, and lints and builds the frontend.

The older print-only scripts that used to live in `tests/` are kept in [`backend/scripts/manual_checks`](backend/scripts/manual_checks) for exploring a single check by hand.

## Project layout

```text
backend/
  main.py                  FastAPI app: /analyze and /download-report
  engines/                 one module per check
    digital_forensics/     metadata, validation, ELA, noise
    visual_analysis/       lighting, clone, texture, background, anatomy
    model_analysis/        the heuristic roll-up
  services/                pipeline, scoring, PDF report
  samples/                 two sample images for tests and demos
  scripts/manual_checks/   one-off scripts for trying a single check
  tests/                   pytest suite
frontend/                  React 19 + Vite app
docs/                      project page (GitHub Pages)
```

## What I would do next

- Tune the thresholds on a labelled set of real and AI-generated images and report precision and recall.
- Replace the face check with something that does not penalise images that simply contain no people.
- Use the checks that are computed but not scored yet (noise, metadata, the roll-up), or remove them.
- Add a trained classifier next to the rules and show both, which is the direction of v2.

## Author

[Ravitej Hegde](https://github.com/Ravitejhegde) · [Portfolio](https://ravitejhegde.github.io/)

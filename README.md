# PhytoSense AI — NVIDIA API edition

A static Progressive Web App frontend for GitHub Pages and a Python FastAPI backend for Render. The backend calls NVIDIA's OpenAI-compatible chat completions API. Your NVIDIA key stays on Render and is never placed in browser code.

## Project structure

```text
PhytoSense-AI-NVIDIA/
├── index.html
├── styles.css
├── app.js
├── manifest.webmanifest
├── sw.js
├── render.yaml
├── README.md
├── assets/
│   └── icon.svg
└── backend/
    ├── main.py
    └── requirements.txt
```

## 1. Configure the backend

1. Create an API key in NVIDIA API Catalog.
2. Push this project to a GitHub repository.
3. In Render, create a **Blueprint** from that repository (or create a Python web service manually).
4. If creating manually, set **Root Directory** to `backend`, build command to `pip install -r requirements.txt`, and start command to `uvicorn main:app --host 0.0.0.0 --port $PORT`.
5. Add Render environment variables:
   - `NVIDIA_API_KEY`: your secret NVIDIA API key.
   - `NVIDIA_MODEL`: exact enabled model ID from NVIDIA API Catalog. For photo analysis, choose a model whose catalog/API documentation explicitly supports image or vision input.
   - `ALLOWED_ORIGINS`: `https://YOUR-GITHUB-USERNAME.github.io` (origin only; no repository path). For this project's prior GitHub Pages address, use `https://tamilselvan391396-prog.github.io`.
6. Deploy and test `https://YOUR-RENDER-SERVICE.onrender.com/health`.

**Important:** NVIDIA model IDs and vision support vary. Do not assume a text-only model can analyze photos. Choose an enabled vision-language model for image analysis. The code intentionally leaves `NVIDIA_MODEL` unset until you select a valid model.

## 2. Configure the frontend

Open `app.js` and replace:

```js
const API_BASE = "https://YOUR-RENDER-SERVICE.onrender.com";
```

with your actual Render service URL (no trailing slash).

## 3. Deploy frontend to GitHub Pages

1. Commit and push the project files to your GitHub repository's root.
2. In GitHub, open **Settings → Pages**.
3. Under Build and deployment, choose **Deploy from a branch**.
4. Select branch `main` (or your default branch) and folder `/ (root)`, then Save.
5. Open your GitHub Pages URL. If the page was previously cached, refresh after the service worker updates.

## 4. Install on Android

1. Open the HTTPS GitHub Pages URL in Chrome on Android.
2. Open Chrome's menu.
3. Choose **Install app** or **Add to Home screen**.
4. Launch PhytoSense AI from the home screen.

## 5. Local backend test

From the `backend` folder:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Set `NVIDIA_API_KEY`, `NVIDIA_MODEL`, and `ALLOWED_ORIGINS`, then run:

```bash
uvicorn main:app --reload
```

API health endpoint: `http://127.0.0.1:8000/health`.

## Notes

- Never put the NVIDIA API key in `app.js`, HTML, or any public GitHub file.
- Image upload limit is 8 MB.
- The PWA shell can load offline, but AI requests require an internet connection and a running backend.
- This app provides educational guidance, not a definitive agricultural diagnosis. Confirm serious crop problems with a qualified local agronomist.

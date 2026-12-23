# TrustScoreAI frontend

React 19 + Vite. It uploads an image to the API (`POST /analyze`) and shows the trust score, risk level,
reasons and indicators, plus a button that downloads the PDF report.

```bash
npm ci
npm run dev        # http://localhost:5173
npm run lint
npm run build
```

Open it at `http://localhost:5173` (not `127.0.0.1`): the API only allows that origin through CORS.
The API address is set in `src/App.jsx` (`http://127.0.0.1:8000`). See the [main README](../README.md) for the backend.

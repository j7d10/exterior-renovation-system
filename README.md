# Facade Theory: AI-Based Exterior Renovation and Cost Estimator

## 1. Introduction
Helps homeowners preview exterior materials on their own house photo and estimate quantities and costs.

## 2. Features
Projects (save, reopen, delete), validated upload, polygon editor, SAM 2 assisted selection, material catalogue, design versions, overlay and AI previews, estimation, PDF report.

## 3. Technology stack
React, Tailwind, Konva, Axios, React Dropzone; FastAPI, Pydantic, SQLAlchemy, SQLite; OpenCV, Pillow, NumPy, SAM 2.1 tiny, FLUX.2 klein 4B (Cloudflare Workers AI); ReportLab.

## 4. Architecture
See ARCHITECTURE.md. React calls FastAPI (routes, services, models, schemas, utils); only the backend holds the API token.

## 5. Workflow
Upload, mark sections, choose materials, preview, confirm measurements, estimate, download report.

## 6. Installation
Python 3.10+ and Node 20+.

    cd backend && python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp -n .env.example .env   # add your Cloudflare ID and token
    uvicorn app.main:app --reload

    cd frontend && npm install && npm run dev

Open http://localhost:5173. Tests (from backend/): `python test_calc.py && python test_api.py`

## 7. API
All except register and login need the session cookie. Interactive docs: /docs.

| Endpoint | Purpose |
|---|---|
| `POST /api/auth/register, /login, /logout; GET /me` | Accounts |
| `GET, POST /api/projects; GET, PUT, DELETE /api/projects/{id}` | Projects, regions, materials, measurements |
| `POST /api/projects/upload` | Upload and validate |
| `POST /api/projects/{id}/photos` | Extra views |
| `POST /api/projects/{id}/detect` | Automatic section detection |
| `POST /api/projects/{id}/segment` | SAM 2 outline from a box |
| `POST /api/projects/{id}/redesign` | Material overlay |
| `POST /api/projects/{id}/ai` | AI preview |
| `POST /api/projects/{id}/estimation` | Areas, quantities, costs |
| `GET /api/projects/{id}/report` | PDF |
| `GET /api/materials, /api/materials/{id}` | Catalogue |

## 8. Area estimation
Regions are polygons. Scale comes from a reference line, else door height (default 7 ft), else an assumed 40 ft photo width. Windows and doors are subtracted and overlaps count once. Typed width x height overrides. Pillar = exposed perimeter x height. Railing = length plus extra.

## 9. Quantity and cost
Paint = area x coats / coverage. Tiles = area / tile area, rounded up. Others = area / coverage. Wastage is added. Material = quantity x rate (tiles priced per sq ft). Labour = area or length x labour rate.

## 10. AI integration
SAM 2 runs locally and outlines a boxed area; the user labels it. FLUX.2 edits a crop per section through Cloudflare, and only pixels inside the region mask are kept. The photo crop is sent to Cloudflare.

Auto-detect uses SegFormer B0 (ADE20K, NVIDIA non-commercial research licence). It finds walls, windows, doors, columns, railings and fences, not balconies, parapets or roof edges.

## 11. Assumptions and limitations
See LIMITATIONS.md.

## 12. Future improvements
Perspective correction, automatic component detection, login, PostgreSQL, cloud storage, deployment.

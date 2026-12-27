# Architecture
```mermaid
flowchart LR
 UI[React + Konva] -->|REST, session cookie| API[FastAPI]
 API --> DB[(SQLite)]
 API --> IMG[OpenCV, Pillow, NumPy]
 API --> SEG[SegFormer B0: auto-detect, local]
 API --> SAM[SAM 2.1: box-assisted outline, local]
 API -->|photo crop| GEN[FLUX.2 klein on Cloudflare]
 API --> PDF[ReportLab]
```
# User workflow
```mermaid
flowchart TD
 L[Log in] --> A[Upload and validate] --> B[Detect or draw sections] --> C[Correct outlines] --> D[Apply materials] --> E[Overlay or AI preview] --> F[Confirm measurements] --> G[Quantities and costs] --> H[PDF report]
```

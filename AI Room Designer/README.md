# AI Interior Designer

A production-ready Streamlit application for transforming uploaded room photos into AI-generated interior designs.

## Features
- Modern landing page and responsive UI
- Upload room images, preview them, and draw a mask for targeted editing
- Generate redesigned interiors using an AI image-to-image workflow with a robust fallback engine
- Save generated works to a local gallery and history
- Adjust settings for theme, resolution, inference steps, guidance scale, and seed

## Installation
```bash
pip install -r requirements.txt
```

## Run
```bash
streamlit run app.py
```

## Notes
- The app uses Stable Diffusion when the required packages and model access are available.
- If the full model is unavailable, it automatically falls back to a built-in procedural enhancement engine so the experience remains functional.

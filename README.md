# PPTX to PDF Converter

A cross-platform **PPTX to PDF converter** built with **Python**, **FastAPI**, and **LibreOffice** running in `--headless` mode. It converts `.pptx` presentations into `.pdf` files without requiring Microsoft PowerPoint, includes a browser upload interface with separate CSS styling (`static/styles.css`) and a `POST /convert` API endpoint, and ships with a `Dockerfile` for free container hosting on Render.

---

## How It Works

1. **Core Engine (`converter.py`)**: Validates that the input path exists and has a `.pptx` extension, automatically detects `soffice` (Windows) or `libreoffice` (Linux/Docker) in `PATH`, creates the output directory if needed, and executes LibreOffice in headless mode (`--headless --convert-to pdf`) with a 60-second subprocess timeout.
2. **Web Server (`app.py`)**: Mounts `static/` at `/static`, serves an HTML upload page at `GET /`, and exposes `POST /convert` to accept uploaded `.pptx` files, write them to an isolated temporary directory, run `convert_pptx_to_pdf`, and return the generated `.pdf` as a `FileResponse`.
3. **Containerization (`Dockerfile`)**: Uses `python:3.12-slim`, installs `libreoffice-impress` and `fonts-liberation` via `apt-get`, installs Python dependencies from `requirements.txt`, copies project files into `/app`, and starts `uvicorn` on `${PORT}` (defaulting to `8000`).

---

## Project Structure

```text
pptx_to_pdf/
├── .venv/               # Local Python virtual environment (excluded via .gitignore / .dockerignore)
├── output/              # Local PDF output folder created by converter.py (excluded via .gitignore / .dockerignore)
├── static/
│   └── styles.css       # Stylesheet for the upload UI served at /static/styles.css
├── .dockerignore        # Files and folders excluded when building the Docker image
├── .gitignore           # Files and folders excluded from Git commits
├── app.py               # FastAPI application (GET / upload page and POST /convert endpoint)
├── converter.py         # Headless LibreOffice conversion logic and CLI runner
├── Dockerfile           # Docker image definition with Python, LibreOffice Impress & fonts
├── README.md            # Project documentation
└── requirements.txt     # Python package dependencies (fastapi, uvicorn, python-multipart)
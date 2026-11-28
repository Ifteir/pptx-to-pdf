import tempfile
from pathlib import Path
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from converter import convert_pptx_to_pdf

app = FastAPI(title="PPTX to PDF Converter")

BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>PPTX to PDF Converter</title>
        <link rel="stylesheet" href="/static/styles.css" />
      </head>
      <body>
        <div class="card">
          <span class="badge">SLIDES TO PDF</span>
          <h1>PPTX to PDF Converter</h1>
          <p class="subtitle">Turn your PowerPoint presentation into a clean PDF in seconds.</p>

          <form id="convert-form" action="/convert" method="post" enctype="multipart/form-data">
            <label for="file-input" class="drop-zone" id="drop-zone">
              <span class="drop-icon">🎨</span>
              <span class="drop-title">Choose a .pptx file or drag it here</span>
              <span class="drop-hint">Supports PowerPoint (.pptx) presentations</span>
              <div id="file-name"></div>
            </label>
            <input id="file-input" type="file" name="file" accept=".pptx" required />
            <button type="submit" id="submit-btn">Convert to PDF</button>
          </form>

          <div class="status" id="status"></div>
        </div>

        <script>
          const fileInput = document.getElementById("file-input");
          const fileNameDisplay = document.getElementById("file-name");
          const dropZone = document.getElementById("drop-zone");
          const form = document.getElementById("convert-form");
          const submitBtn = document.getElementById("submit-btn");
          const statusEl = document.getElementById("status");

          function updateFileLabel(file) {
            fileNameDisplay.textContent = file ? `Selected: ${file.name}` : "";
          }

          fileInput.addEventListener("change", () => {
            updateFileLabel(fileInput.files[0]);
          });

          ["dragenter", "dragover"].forEach((eventName) => {
            dropZone.addEventListener(eventName, (e) => {
              e.preventDefault();
              dropZone.classList.add("dragover");
            });
          });

          ["dragleave", "drop"].forEach((eventName) => {
            dropZone.addEventListener(eventName, (e) => {
              e.preventDefault();
              dropZone.classList.remove("dragover");
            });
          });

          dropZone.addEventListener("drop", (e) => {
            if (e.dataTransfer.files.length > 0) {
              fileInput.files = e.dataTransfer.files;
              updateFileLabel(fileInput.files[0]);
            }
          });

          form.addEventListener("submit", async (e) => {
            e.preventDefault();
            if (!fileInput.files.length) return;

            const formData = new FormData();
            formData.append("file", fileInput.files[0]);

            submitBtn.disabled = true;
            submitBtn.textContent = "Converting...";
            statusEl.textContent = "Rendering slides to PDF, please wait...";

            try {
              const response = await fetch("/convert", {
                method: "POST",
                body: formData,
              });

              if (!response.ok) {
                const err = await response.json().catch(() => ({}));
                throw new Error(err.detail || "Conversion failed.");
              }

              const blob = await response.blob();
              const downloadUrl = URL.createObjectURL(blob);
              const link = document.createElement("a");
              const baseName = fileInput.files[0].name.replace(/\\.pptx$/i, "");
              link.href = downloadUrl;
              link.download = `${baseName}.pdf`;
              document.body.appendChild(link);
              link.click();
              link.remove();
              URL.revokeObjectURL(downloadUrl);

              statusEl.textContent = "Done! Your PDF download has started.";
            } catch (error) {
              statusEl.textContent = `Error: ${error.message}`;
            } finally {
              submitBtn.disabled = false;
              submitBtn.textContent = "Convert to PDF";
            }
          });
        </script>
      </body>
    </html>
    """


@app.post("/convert")
async def convert_endpoint(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pptx"):
        raise HTTPException(status_code=400, detail="Please upload a .pptx file.")

    tmp_dir = Path(tempfile.mkdtemp())
    input_file = tmp_dir / Path(file.filename).name

    with input_file.open("wb") as buffer:
        buffer.write(await file.read())

    try:
        pdf_file = convert_pptx_to_pdf(str(input_file), str(tmp_dir / "out"))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return FileResponse(
        path=str(pdf_file),
        media_type="application/pdf",
        filename=pdf_file.name,
    )
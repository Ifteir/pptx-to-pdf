import shutil
import subprocess
from pathlib import Path


def get_libreoffice_binary() -> str:
    for binary in ("soffice", "libreoffice"):
        if shutil.which(binary):
            return binary
    raise FileNotFoundError(
        "Neither 'soffice' nor 'libreoffice' was found in PATH. "
        "Install LibreOffice and add its program folder to PATH."
    )


def convert_pptx_to_pdf(input_pptx: str, output_dir: str = "output") -> Path:
    pptx_path = Path(input_pptx).resolve()
    out_path = Path(output_dir).resolve()

    if not pptx_path.exists():
        raise FileNotFoundError(f"Input file not found: {pptx_path}")
    if pptx_path.suffix.lower() != ".pptx":
        raise ValueError("Input file must be a .pptx presentation")

    out_path.mkdir(parents=True, exist_ok=True)
    binary = get_libreoffice_binary()

    cmd = [
        binary,
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(out_path),
        str(pptx_path),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        raise RuntimeError(f"LibreOffice conversion failed: {result.stderr}")

    pdf_path = out_path / f"{pptx_path.stem}.pdf"
    if not pdf_path.exists():
        raise FileNotFoundError("Expected output PDF was not generated.")

    return pdf_path


if __name__ == "__main__":
    generated_pdf = convert_pptx_to_pdf("sample.pptx", "output")
    print(f"Converted successfully: {generated_pdf}")
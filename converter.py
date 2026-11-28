import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def get_libreoffice_binary() -> str:
    for binary in ("soffice", "libreoffice"):
        if shutil.which(binary):
            return binary
    raise FileNotFoundError(
        "Neither 'soffice' nor 'libreoffice' was found in PATH."
    )


def convert_pptx_to_pdf(input_pptx: str, output_dir: str = "output") -> Path:
    pptx_path = Path(input_pptx).resolve()
    out_path = Path(output_dir).resolve()

    if not pptx_path.exists():
        raise FileNotFoundError(f"File not found: {pptx_path}")
    if pptx_path.suffix.lower() != ".pptx":
        raise ValueError("Input file must be a .pptx presentation")

    out_path.mkdir(parents=True, exist_ok=True)
    binary = get_libreoffice_binary()

    with tempfile.TemporaryDirectory(prefix="lo_profile_") as profile_dir:
        profile_uri = Path(profile_dir).as_uri()
        cmd = [
            binary,
            "--headless",
            f"-env:UserInstallation={profile_uri}",
            "--convert-to",
            "pdf",
            "--outdir",
            str(out_path),
            str(pptx_path),
        ]

        env = os.environ.copy()
        env["HOME"] = "/tmp"

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=180,
            env=env,
        )

    if result.returncode != 0:
        raise RuntimeError(f"Conversion failed: {result.stderr}")

    pdf_path = out_path / f"{pptx_path.stem}.pdf"
    if not pdf_path.exists():
        raise FileNotFoundError("PDF output was not created.")

    return pdf_path
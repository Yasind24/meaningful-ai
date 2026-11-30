"""Tests for scripts/pdf_check.py. Run with: python -m pytest skills/honest-resume/tests"""
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "pdf_check.py"
sys.path.insert(0, str(SCRIPT.parent))
import pdf_check  # noqa: E402


def minimal_pdf(text: str) -> bytes:
    """Build a one-page PDF that shows `text` in Helvetica, with a valid xref table."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


@pytest.fixture
def pdf(tmp_path):
    path = tmp_path / "resume.pdf"
    path.write_bytes(minimal_pdf("Jane Example Experience"))
    return path


def test_pypdf_reads_pages_and_text(pdf):
    pytest.importorskip("pypdf")
    pages, text = pdf_check.with_pypdf(str(pdf))
    assert pages == 1
    assert "Jane Example" in text


def test_script_prints_page_count_and_text(pdf):
    pytest.importorskip("pypdf")
    out = subprocess.run([sys.executable, str(SCRIPT), str(pdf)], capture_output=True, text=True, check=True).stdout
    assert out.startswith("Pages: 1")
    assert "Jane Example Experience" in out


def test_falls_through_to_next_reader(pdf, monkeypatch, capsys):
    def broken(_):
        raise RuntimeError("unavailable")

    monkeypatch.setattr(pdf_check, "with_pypdf", broken)
    monkeypatch.setattr(pdf_check, "with_pdftotext", lambda p: (2, "from fallback"))
    monkeypatch.setattr(sys, "argv", ["pdf_check.py", str(pdf)])
    pdf_check.main()
    assert "Pages: 2" in capsys.readouterr().out


def test_exits_with_help_when_no_reader_works(pdf, monkeypatch, capsys):
    def broken(_):
        raise RuntimeError("unavailable")

    for name in ("with_pypdf", "with_pdftotext", "with_swift"):
        monkeypatch.setattr(pdf_check, name, broken)
    monkeypatch.setattr(sys, "argv", ["pdf_check.py", str(pdf)])
    with pytest.raises(SystemExit) as exc:
        pdf_check.main()
    assert exc.value.code == 1
    assert "pip install pypdf" in capsys.readouterr().out

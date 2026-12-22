"""Vérifie une installation Windows : à lancer avec SON Python, <dossier>\\python\\python.exe windows_installation.py.
Le PATH est réduit à Windows : chaque outil doit venir du dossier installé."""
import os
import shutil
import subprocess
import sys
import tempfile

APP = os.path.dirname(os.path.dirname(os.path.abspath(sys.executable)))
os.environ["PATH"] = os.path.join(os.environ["SystemRoot"], "System32")
os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QPA_FONTDIR=os.path.join(os.environ["SystemRoot"], "Fonts"))
sys.path.insert(0, os.path.join(APP, "scripts"))
import plateforme  # noqa: E402
import pymupdf  # noqa: E402

echecs = 0


def ok(cond, texte):
    global echecs
    echecs += not cond
    print("OK  " if cond else "ÉCHEC", texte)


def lancer(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=240)
    return r.returncode, r.stdout + r.stderr


for outil in ("qpdf", "pdftoppm", "pdfinfo", plateforme.GS, "tesseract", "magick"):
    chemin = shutil.which(outil) or ""
    ok(chemin.lower().startswith(APP.lower()), "%s livré : %s" % (outil, chemin))

d = tempfile.mkdtemp()
pdf, png, ocr = (os.path.join(d, n) for n in ("a.pdf", "a.png", "ocr.pdf"))
doc = pymupdf.open()
doc.new_page().insert_text((72, 100), "Bonjour le monde", fontsize=28)
doc.save(pdf)
doc.close()
code, sortie = lancer(*plateforme.CONVERT, "-density", "200", pdf, "-background", "white", "-flatten", png)
ok(code == 0 and os.path.isfile(png), "ImageMagick lit un PDF (Ghostscript) " + sortie[-200:])
code, sortie = lancer("tesseract", png, "stdout", "-l", "fra", "--psm", "3", "tsv")
ok(code == 0 and "Bonjour" in sortie, "Tesseract en français " + sortie[-200:])
image_pdf = os.path.join(d, "image.pdf")
doc = pymupdf.open()
doc.new_page().insert_image(pymupdf.Rect(0, 0, 595, 842), filename=png)
doc.save(image_pdf)
doc.close()
code, sortie = lancer(*plateforme.OCRMYPDF, "--language", "fra", "--rotate-pages", image_pdf, ocr)
texte = pymupdf.open(ocr)[0].get_text() if os.path.isfile(ocr) else ""
ok("Bonjour" in texte, "ocrmypdf rend le texte cherchable " + sortie[-300:])

from PyQt6.QtWidgets import QApplication  # noqa: E402
app = QApplication([])
import pdf_page_picker  # noqa: E402
w = pdf_page_picker.PdfPagePickerWindow(None, [])
w.work_dir_obj = tempfile.TemporaryDirectory()
w.pdf_path = pdf
w.build_ui()
ok(w is not None, "la fenêtre de l'éditeur se construit")
print("--- %d échec(s)" % echecs)
sys.stdout.flush()
plateforme.quitter(1 if echecs else 0)

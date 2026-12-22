"""« PDF vers ODT » sous Windows : même déroulé que convert_pdf_to_odt.sh (mise en page ou texte simple, OCR pour un scan).
Appelé par l'éditeur : python odt_windows.py fichier.pdf, avec ODT_OUTPUT_DIR, OCR_LANGUES et LIBREOFFICE_BIN."""
import os
import shutil
import subprocess
import sys
import tempfile

import office
import plateforme  # outils ajoutés au PATH, pas de fenêtre noire

ICI = os.path.dirname(os.path.abspath(__file__))


def dlg(*args):
    """Fenêtre de qtdialog.py : (code de sortie, réponse)."""
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ICI, "qtdialog.py"), *args],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout.strip()


def _texte(pdf):
    return subprocess.run(["pdftotext", "-enc", "UTF-8", pdf, "-"], capture_output=True, text=True,
                          encoding="utf-8").stdout


def etat_du_texte(texte):
    """« scan » (presque pas de texte), « charabia » (des symboles à la place des lettres) ou « ok »."""
    utile = "".join(texte.split())
    if len(utile) < 20:
        return "scan"
    return "charabia" if sum(c.isalnum() for c in utile) * 100 // len(utile) < 25 else "ok"


def convertir(pdf):
    nom = os.path.basename(pdf)
    base = os.path.splitext(nom)[0]
    sortie_dir = os.environ.get("ODT_OUTPUT_DIR") or os.path.dirname(os.path.abspath(pdf))
    sortie = os.path.join(sortie_dir, base + ".odt")
    code, mode = dlg("--title", "Convertir en ODT", "--radiolist", f"Comment convertir {nom} en ODT ?",
                     "layout", "Mise en page conservée (tableaux, mise en forme) - texte modifiable bloc par bloc", "on",
                     "plain", "Texte simple, entièrement modifiable - sans mise en forme ni tableaux", "off")
    if code != 0 or not mode:
        return
    with tempfile.TemporaryDirectory() as travail:          # le PDF d'origine et son dossier restent intacts
        source = pdf
        etat = etat_du_texte(_texte(pdf))
        if etat != "ok":
            pourquoi = ("Le texte caché de ce PDF est inutilisable (des symboles à la place des lettres)."
                        if etat == "charabia" else "Ce PDF ne semble pas contenir de texte exploitable (probablement un scan).")
            if dlg("--title", "Convertir en ODT", "--yesno",
                   pourquoi + "\n\nLancer la reconnaissance de texte (OCR) avant de convertir ?")[0] == 0:
                source = os.path.join(travail, "ocr", nom)
                os.makedirs(os.path.dirname(source))
                r = subprocess.run([*plateforme.OCRMYPDF, "--language", os.environ.get("OCR_LANGUES") or "fra",
                                    "--force-ocr" if etat == "charabia" else "--skip-text", pdf, source],
                                   capture_output=True, text=True)
                if r.returncode != 0 or not os.path.isfile(source):
                    dlg("--title", "Convertir en ODT", "--error", f"Échec de l'OCR :\n{r.stderr[-500:]}")
                    return
        options = ['--infilter=writer_pdf_import']
        if mode == "plain":
            options = []
            texte = os.path.join(travail, base + ".txt")
            with open(texte, "w", encoding="utf-8-sig") as f:  # BOM : LibreOffice reconnaît l'UTF-8 (accents)
                f.write(_texte(source))
            source = texte
        lo = os.environ.get("LIBREOFFICE_BIN") or office.chemin_libreoffice()
        r = subprocess.run([lo, "--headless", office.option_profil(os.path.join(travail, "profil")), *options,
                            "--convert-to", "odt", "--outdir", travail, source],
                           capture_output=True, text=True, timeout=3000)
        produit = os.path.join(travail, base + ".odt")
        if os.path.isfile(produit):
            shutil.move(produit, sortie)
            dlg("--title", "Conversion terminée", "--passivepopup", f"Document ODT créé :\n{sortie}", "5")
        else:
            dlg("--title", "Convertir en ODT", "--error", f"Échec de la conversion de {nom} en ODT.\n{r.stderr[-500:]}")


if __name__ == "__main__":
    for fichier in sys.argv[1:]:
        if os.path.isfile(fichier):
            convertir(fichier)

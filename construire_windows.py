#!/usr/bin/env python3
"""Construit l'installeur Windows, sur le modèle de construire_appimage.py : une copie de Python avec les seuls paquets
utiles, les scripts et les outils (qpdf, Poppler, Ghostscript, Tesseract, ImageMagick), puis Inno Setup.
Usage : py -3 construire_windows.py   ->   dist\\Editeur-PDF-avance-X.Y.Z-windows.exe
LibreOffice et NAPS2 ne sont pas inclus (à installer à part). Données d'OCR : outils\\tessdata."""
import glob
import os
import shutil
import subprocess
import sys
from importlib import metadata

from packaging.requirements import Requirement

RACINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RACINE, "scripts"))
import projet  # noqa: E402

PAQUETS = ("PyQt6", "PyMuPDF", "pikepdf", "ocrmypdf")
DIST = os.path.join(RACINE, "dist")
APP = os.path.join(DIST, "app")
PROGRAMMES = os.environ["ProgramFiles"]
LOCAL = os.environ["LOCALAPPDATA"]


def trouver(*motifs):
    for m in motifs:
        r = sorted(glob.glob(m), reverse=True)
        if r:
            return r[0]
    sys.exit("ERREUR : introuvable : " + " ou ".join(motifs))


def copier(source, dest, *ignorer):
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", *ignorer), dirs_exist_ok=True)


def python_embarque():
    base, cible = sys.base_prefix, os.path.join(APP, "python")
    os.makedirs(cible)
    for f in glob.glob(os.path.join(base, "*.exe")) + glob.glob(os.path.join(base, "*.dll")):
        shutil.copy2(f, cible)
    copier(os.path.join(base, "DLLs"), os.path.join(cible, "DLLs"), "*.ico", "_tkinter*", "tcl*", "tk*")
    copier(os.path.join(base, "Lib"), os.path.join(cible, "Lib"),
           "site-packages", "test", "tests", "tkinter", "idlelib", "ensurepip", "turtledemo")
    shutil.copy2(os.path.join(base, "LICENSE.txt"), cible)
    paquets(os.path.join(cible, "Lib", "site-packages"))


def paquets(cible):
    """Les paquets demandés et tout ce dont ils dépendent, tels qu'ils sont installés ici."""
    a_voir, vus = [(n, ()) for n in PAQUETS], {}
    while a_voir:
        nom, extras = a_voir.pop()
        cle = nom.lower().replace("_", "-").replace(".", "-")
        voulus = set(extras) | {""}
        if voulus <= vus.get(cle, set()):
            continue
        vus[cle] = voulus | vus.get(cle, set())
        d = metadata.distribution(nom)
        for ligne in d.requires or []:
            r = Requirement(ligne)
            # « pikepdf[pdfa] » : les dépendances de l'option demandée comptent aussi
            if r.marker is None or any(r.marker.evaluate({"extra": e}) for e in vus[cle]):
                a_voir.append((r.name, tuple(r.extras)))
        for f in d.files or []:
            if ".." in f.parts or "__pycache__" in f.parts or not os.path.isfile(f.locate()):
                continue
            dest = os.path.join(cible, *f.parts)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(f.locate(), dest)
    print(len(vus), "paquets Python copiés")


def outils():
    o = os.path.join(APP, "outils")
    copier(trouver(PROGRAMMES + r"\qpdf*\bin"), os.path.join(o, "qpdf"))
    copier(trouver(PROGRAMMES + r"\Tesseract-OCR"), os.path.join(o, "tesseract"), "tessdata", "*.html", "unins*")
    copier(os.path.join(RACINE, "outils", "tessdata"), os.path.join(o, "tessdata"), "*.jar")
    copier(trouver(PROGRAMMES + r"\ImageMagick-7*"), os.path.join(o, "imagemagick"), "www", "images", "unins*", "include", "lib")
    gs = trouver(PROGRAMMES + r"\gs\gs*")
    for d in ("bin", "lib", "Resource", "iccprofiles"):
        copier(os.path.join(gs, d), os.path.join(o, "gs", d), "*.lib")
    poppler = trouver(LOCAL + r"\Microsoft\WinGet\Packages\oschwartz10612.Poppler*\*")
    copier(os.path.join(poppler, "Library", "bin"), os.path.join(o, "poppler", "Library", "bin"))
    copier(os.path.join(poppler, "share"), os.path.join(o, "poppler", "share"))


def main():
    if os.path.isdir(APP):
        shutil.rmtree(APP)
    python_embarque()
    copier(os.path.join(RACINE, "scripts"), os.path.join(APP, "scripts"), "*.sh")
    outils()
    for n in ("LICENSE", "LICENCES-ET-SOURCES.md"):
        shutil.copy2(os.path.join(RACINE, n), APP)
    guide = os.path.join(RACINE, "docs", "Mode-d-emploi-Editeur-PDF-Windows.pdf")     # ouvert par le bouton « Mode d'emploi »
    if not os.path.isfile(guide):
        sys.exit("ERREUR : lancez d'abord docs/generer_mode_emploi_windows.py")
    os.makedirs(os.path.join(APP, "docs"))
    shutil.copy2(guide, os.path.join(APP, "docs"))
    iscc = trouver(LOCAL + r"\Programs\Inno Setup 6\ISCC.exe", os.environ["ProgramFiles(x86)"] + r"\Inno Setup 6\ISCC.exe")
    subprocess.run([iscc, "/Qp", "/DVersion=" + projet.VERSION_EDITION, os.path.join(RACINE, "installeur_windows.iss")], check=True)


if __name__ == "__main__":
    main()

"""Différences entre Linux et Windows, au même endroit. Sous Linux, ce module ne change rien."""
import glob
import os
import subprocess
import sys

WINDOWS = sys.platform == "win32"

# Sous Windows, « convert.exe » est un outil disque du système : ImageMagick 7 s'appelle « magick ».
CONVERT = ["magick"] if WINDOWS else ["convert"]
IDENTIFY = ["magick", "identify"] if WINDOWS else ["identify"]
GS = "gswin64c" if WINDOWS else "gs"
# En module : le lancement ocrmypdf.exe garde le chemin du Python d'installation, faux dans la version installée.
OCRMYPDF = [sys.executable, "-m", "ocrmypdf"] if WINDOWS else ["ocrmypdf"]
# Scanner : sous Windows, scan_windows.py se fait passer pour « scanimage » et pilote NAPS2.
SCANIMAGE = ([sys.executable, "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "scan_windows.py")]
             if WINDOWS else ["scanimage"])


def _preparer_windows():
    """Ajoute les outils au PATH de l'éditeur (le PATH de Windows n'est pas modifié)."""
    racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    programmes = os.environ.get("ProgramFiles", r"C:\Program Files")
    paquets = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages")
    motifs = [os.path.join(programmes, "qpdf*", "bin"), os.path.join(programmes, "Tesseract-OCR"),
              os.path.join(programmes, "ImageMagick-7*"), os.path.join(programmes, "gs", "*", "bin"),
              os.path.join(paquets, "oschwartz10612.Poppler*", "*", "Library", "bin")]
    dossiers = [d for m in motifs for d in sorted(glob.glob(m), reverse=True)]     # version la plus récente d'abord
    # Version installée : les outils livrés avec l'éditeur passent avant ceux de l'ordinateur.
    embarques = [os.path.join(racine, "outils", *p.split("/"))
                 for p in ("qpdf", "tesseract", "imagemagick", "gs/bin", "poppler/Library/bin")]
    dossiers = [d for d in embarques if os.path.isdir(d)] + dossiers
    magick = os.path.join(racine, "outils", "imagemagick")
    if os.path.isdir(magick):
        os.environ.update(MAGICK_HOME=magick, MAGICK_CONFIGURE_PATH=magick,
                          MAGICK_CODER_MODULE_PATH=os.path.join(magick, "modules", "coders"),
                          MAGICK_FILTER_MODULE_PATH=os.path.join(magick, "modules", "filters"))
    os.environ["PATH"] = os.pathsep.join(dossiers + [os.environ.get("PATH", "")])
    tessdata = os.path.join(racine, "outils", "tessdata")
    if os.path.isdir(tessdata):
        os.environ["TESSDATA_PREFIX"] = tessdata

    initial = subprocess.Popen.__init__

    def sans_console(self, *args, **kw):
        """Pas de fenêtre noire à chaque outil lancé, et pas de plantage sur un message non UTF-8."""
        kw["creationflags"] = kw.get("creationflags", 0) | subprocess.CREATE_NO_WINDOW
        if (kw.get("text") or kw.get("universal_newlines")) and not kw.get("errors"):
            kw["errors"] = "replace"
        initial(self, *args, **kw)

    subprocess.Popen.__init__ = sans_console


if WINDOWS:
    _preparer_windows()


def quitter(code):
    """Sortie directe. Sous Windows, os._exit décharge encore les DLL de Qt, qui plantent alors (« access violation »,
    proposé comme arrêt brutal au lancement suivant) : TerminateProcess ferme sans ce déchargement."""
    if WINDOWS:
        import ctypes
        noyau = ctypes.windll.kernel32
        noyau.GetCurrentProcess.restype = ctypes.c_void_p
        noyau.TerminateProcess(ctypes.c_void_p(noyau.GetCurrentProcess()), ctypes.c_uint(code))
    os._exit(code)

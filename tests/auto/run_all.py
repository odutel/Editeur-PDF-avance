"""Tests automatiques sous Windows : py -3 tests/auto/run_all.py [motif…] (sous Linux : run_all.sh).
Sans écran, un test à la fois, dossier personnel neuf pour chacun. Un test échoue s'il affiche « ÉCHEC », plante ou
dépasse 240 s. Sont écartés ceux qui demandent Linux (faux scanimage et lp en shell, installation, menu Dolphin),
le réseau ou du matériel ; t_windows_lot*.py couvrent l'impression, l'ODT et la numérisation sous Windows."""
import glob
import os
import re
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
ECARTES = re.compile(r"print|impression|imprim|lp\d?\.|calib|scan|_cd_|gravure|maj|composants|courriel|signalement|rapport|"
                     r"boite|paquets|droits|chiffrement|libreoffice_inst|assistant|autoedges|t_nouveau|"
                     r"conversion_pdf")
# Sous Windows, expanduser ignore HOME : les tests comptent dessus. plateforme met les outils au PATH.
ENVELOPPE = """import os, sys, ntpath, runpy, faulthandler
_e = ntpath.expanduser
ntpath.expanduser = lambda p: os.environ['HOME'] + p[1:] if isinstance(p, str) and p.startswith('~') else _e(p)
faulthandler.dump_traceback_later(200, exit=True)
sys.path[:0] = [os.path.join(os.getcwd(), '..', '..', 'scripts'), '.']
import plateforme
runpy.run_path(sys.argv[1], run_name='__main__')"""


def lancer(test):
    """"" si le test passe, sinon une ligne qui dit pourquoi."""
    maison = tempfile.mkdtemp()
    env = dict(os.environ, HOME=maison, USERPROFILE=maison, QT_QPA_PLATFORM="offscreen", PYTHONUTF8="1",
               PYTHONDONTWRITEBYTECODE="1", QT_QPA_FONTDIR=os.path.join(os.environ.get("WINDIR", ""), "Fonts"))
    try:
        r = subprocess.run([sys.executable, "-c", ENVELOPPE, test], cwd=ICI, env=env, capture_output=True,
                           encoding="utf-8", errors="replace", timeout=240)
    except subprocess.TimeoutExpired:
        return "délai dépassé"
    sortie = r.stdout + r.stderr
    if r.returncode == 0 and not re.search(r"^ÉCHEC |Traceback", sortie, re.M):
        return ""
    lignes = [l for l in sortie.splitlines() if re.search(r"ÉCHEC|Error", l)]
    return "code %s : %s" % (r.returncode, lignes[-1][:200] if lignes else sortie.strip()[-200:])


def main(motifs):
    sys.stdout.reconfigure(encoding="utf-8")
    tous = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ICI, "t_*.py")))
    if motifs:
        tous = [t for t in tous if any(m in t for m in motifs)]
    gardes = [t for t in tous if not ECARTES.search(t)]
    echecs = 0
    for test in gardes:
        erreur = lancer(test)
        if erreur:
            echecs += 1
            print("ÉCHEC", test, erreur, flush=True)
    print("--- %d réussis, %d en échec, %d écartés" % (len(gardes) - echecs, echecs, len(tous) - len(gardes)))
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

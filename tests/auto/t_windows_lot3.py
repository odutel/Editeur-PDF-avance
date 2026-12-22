# Windows : scan_windows.py traduit bien les arguments de scanimage pour NAPS2 (aucune numérisation réelle).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import scan_windows as s, scan_tools
ok = lambda c, t: print(("OK  " if c else "ÉCHEC"), t)
cmd, att = s.arguments(scan_tools.scan_args("wia:Scanner [1]", "Gray", 200, None, "ADF Duplex", "a5", "page-size", r"C:\t\x-lot"))
val = lambda o: cmd[cmd.index(o) + 1]
ok((val("--driver"), val("--device"), val("--source"), val("--bitdepth"), val("--dpi"), val("--pagesize")) == ("wia", "Scanner [1]", "duplex", "gray", "200", "a5"), "arguments recto-verso : %s" % cmd)
ok(val("-o").endswith("x-lot-$(nnn).png") and att.endswith("x-lot-*.png"), "une image par feuille")
cmd, att = s.arguments(["-d", "twain:TW-X", "--format=png", "--mode=Color", "--resolution=300", "-o", "p.png"])
ok((val("--source"), val("--pagesize"), att) == ("glass", "a4", "p.png"), "vitre et A4 par défaut")
ok(s.sources(2) == ["Flatbed"] and s.sources(7) == ["Flatbed", "ADF", "ADF Duplex"] and s.sources(0) == ["Flatbed"], "sources annoncées")
s.capacites = lambda n: ["Flatbed", "ADF"]
o = scan_tools.parse_scanner_options(s.aide("wia:X"))
ok(o["sources"] == ["Flatbed", "ADF"] and o["has_feeder"] and not o["has_duplex"] and o["size_option"] == "page-size", "options lues par l'éditeur : %s" % o)

# Parcours complet avec un faux scanner : vitre, chargeur (3 feuilles puis « plus de feuille »), annulation.
import tempfile, subprocess, time
os.environ["QT_QPA_PLATFORM"] = "offscreen"; os.environ["HOME"] = tempfile.mkdtemp()
import plateforme
if not plateforme.WINDOWS:
    sys.exit(0)
from PyQt6.QtWidgets import QApplication, QProgressDialog, QPushButton
from PyQt6.QtCore import QTimer
app = QApplication([]); import pdf_page_picker as m

faux = os.path.join(tempfile.mkdtemp(), "faux.py"); temoin = faux + ".temoin"
open(faux, "w", encoding="utf-8").write('''import sys, subprocess, time
from PyQt6.QtGui import QImage, QColor
def page(p):
    i = QImage(80, 110, QImage.Format.Format_RGB32); i.fill(QColor("white")); i.save(p)
a = sys.argv[1:]
if "lent" in a[1]:      # programme fils qui écrit après 4 s, comme NAPS2 lancé par scan_windows.py
    subprocess.run([sys.executable, "-c", "import time; time.sleep(4); open(%r, 'w')" % sys.argv[0].__add__(".temoin")])
    sys.exit(1)
lot = [x[8:] for x in a if x.startswith("--batch=")]
if lot:
    for n in (1, 2, 3): page(lot[0] % n)
    print("Document feeder out of documents", file=sys.stderr); sys.exit(1)
page(a[a.index("-o") + 1])
''')
plateforme.SCANIMAGE = [sys.executable, faux]
w = m.PdfPagePickerWindow(None, []); w.work_dir_obj = tempfile.TemporaryDirectory()
w.pdf_path = os.path.join(w.work_dir_obj.name, "x.pdf"); w.build_ui()
w.perform_scan("wia:X", "Color", 300); app.processEvents()
ok(len(w.grid_order) == 1, "vitre : une page ajoutée (%d)" % len(w.grid_order))
w.perform_scan("wia:X", "Color", 300, source="ADF"); app.processEvents()
ok(len(w.grid_order) == 4, "chargeur : trois pages de plus (%d en tout)" % len(w.grid_order))
QTimer.singleShot(1500, lambda: [d.findChild(QPushButton).click() for d in w.findChildren(QProgressDialog) if d.isVisible()])
t = time.time(); r = w.perform_scan("wia:lent", "Color", 300)
ok(r is False and time.time() - t < 6, "annulation : arrêt rapide")
time.sleep(5)
ok(not os.path.exists(temoin), "annulation : le programme fils (NAPS2) est arrêté aussi")
sys.stdout.flush(); os._exit(0)

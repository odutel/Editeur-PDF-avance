# Windows : impression par QPrinter (sans « lp ») et conversion ODT avec le vrai LibreOffice. Rien n'est envoyé à une imprimante.
import os, sys, tempfile, shutil, zipfile
os.environ["QT_QPA_PLATFORM"] = "offscreen"; os.environ["HOME"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import plateforme
ok = lambda c, t: print(("OK  " if c else "ÉCHEC"), t)
if not plateforme.WINDOWS:
    sys.exit(0)
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtPrintSupport import QPrinter, QPrinterInfo
app = QApplication([])
import pdf_page_picker as m, pdf_print, odt_windows, office

name = "Microsoft Print to PDF"
if name in QPrinterInfo.availablePrinterNames():
    cfg = {"printer": name, "duplex": "none", "level": "none", "copies": 2, "first": 2, "last": 3, "more": False,
           "test": False, "quality": "normal", "fit": "fit"}
    pdf_print.PrintPanel.exec = lambda self: setattr(self, "was_accepted", True) or 1
    pdf_print.PrintPanel.settings = lambda self: dict(cfg)
    w = m.PdfPagePickerWindow(None, []); w.work_dir_obj = tempfile.TemporaryDirectory()
    res = w._print_setup(QWidget(), 5, True, "essai")
    ok(res is not None and "lp_file" not in res[1], "pas de fichier « lp » sous Windows")
    printer = res[0]
    ok(printer.printerName() == name, "imprimante choisie : " + printer.printerName())
    ok((printer.fromPage(), printer.toPage()) == (2, 3), "plage de pages transmise")
    panel = pdf_print.PrintPanel(None, 3, True)
    ok(panel.quality_combo.isHidden() and not panel.btn_cal.isHidden(), "qualité masquée, étalonnage proposé")

ok(bool(office.chemin_libreoffice()), "LibreOffice trouvé : %s" % office.chemin_libreoffice())
for mode in ("layout", "plain", None):
    d = tempfile.mkdtemp(); pdf = os.path.join(d, "Été à Brest.pdf")
    shutil.copy(os.path.join(HERE, "data", "test_ia.pdf"), pdf)
    odt_windows.dlg = lambda *a, mode=mode: ((0, mode) if mode else (1, "")) if "--radiolist" in a else (0, "")
    odt_windows.convertir(pdf)
    out = os.path.splitext(pdf)[0] + ".odt"
    if mode:
        ok(os.path.isfile(out) and len(zipfile.ZipFile(out).read("content.xml")) > 1000, mode + " : ODT créé")
    else:
        ok(os.listdir(d) == [os.path.basename(pdf)], "annuler : rien de créé")
# import d'un fichier texte : passe aussi par LibreOffice
d = tempfile.mkdtemp(); txt = os.path.join(d, "note.txt"); open(txt, "w", encoding="utf-8").write("Bonjour à tous")
w = m.PdfPagePickerWindow(None, []); w.pdf_path = os.path.join(d, "x.pdf"); w.work_dir_obj = tempfile.TemporaryDirectory()
w.build_ui(); w.import_paths([txt]); app.processEvents()
ok(len(w.grid_order) == 1, "fichier texte importé comme page")
sys.stdout.flush(); os._exit(0)

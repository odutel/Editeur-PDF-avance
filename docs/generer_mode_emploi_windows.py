#!/usr/bin/env python3
"""Mode d'emploi Windows (ODT, et PDF pour le bouton « Mode d'emploi »), en français : les chapitres de l'auteur
(contenu_editeur.py) adaptés à Windows, avec leurs captures, plus les chapitres propres à Windows.
Usage : py -3 -X utf8 docs/generer_mode_emploi_windows.py   (LibreOffice requis)."""
import base64
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path[:0] = [ICI, os.path.join(RACINE, "scripts")]
import contenu_editeur  # noqa: E402
import office  # noqa: E402
import projet  # noqa: E402

NOM = "Mode-d-emploi-Editeur-PDF-Windows"
REGLAGES = "%USERPROFILE%\\.config\\dolphin-scripts\\"
CHAPITRES = ["editeur", "visionneuse", "scans", "proteger", "finir", "formulaires", "raccourcis"]

INSTALLER = """
<h1>Bienvenue</h1>
<p>L'Éditeur de PDF avancé est un logiciel libre et gratuit pour composer, retoucher et enregistrer des PDF : réordonner
des pages, ajouter des images ou des scans, redresser et nettoyer un scan, masquer une information, signer, remplir un
formulaire, imprimer. Il a été créé sous Linux par Joffrey ; ce mode d'emploi décrit sa version Windows.</p>
<h2>Installer</h2>
<ol>
<li>Lancez <b>Editeur-PDF-avance-VERSION-windows.exe</b>.</li>
<li>Le fichier n'est pas signé : si Windows SmartScreen le bloque, cliquez « Informations complémentaires », puis
« Exécuter quand même ».</li>
<li>Acceptez la licence et cochez au besoin « Raccourci sur le Bureau ».</li>
</ol>
<p>L'installation se fait pour votre compte seul, sans mot de passe administrateur.</p>
<h2>Deux logiciels à installer à part</h2>
<table border="1" cellpadding="4">
<tr><th>Logiciel</th><th>Sert à</th><th>Où le trouver</th></tr>
<tr><td>LibreOffice</td><td>Ajouter un document docx ou odt ; bouton « En ODT »</td><td>fr.libreoffice.org</td></tr>
<tr><td>NAPS2</td><td>Numériser et étalonner l'imprimante</td><td>naps2.com</td></tr>
</table>
<p>Sans eux, tout le reste fonctionne. Les autres outils (Ghostscript, Poppler, qpdf, ImageMagick, Tesseract) sont
livrés avec l'éditeur.</p>
<h2>Langues de la reconnaissance de texte</h2>
<p>Le français et l'anglais sont fournis. Pour une autre langue, téléchargez son fichier « .traineddata » depuis le
projet Tesseract (github.com/tesseract-ocr/tessdata_fast) et copiez-le dans le sous-dossier <b>outils\\tessdata</b> du
dossier d'installation.</p>
<h2>Mettre à jour et désinstaller</h2>
<p>La version Windows ne recherche pas de mise à jour : installez la nouvelle version par-dessus l'ancienne. Pour
désinstaller : Paramètres de Windows → Applications → Applications installées → Éditeur de PDF avancé. Vos documents ne
sont pas touchés.</p>
"""

FIN = """
<h1>Dépannage</h1>
<h2>Aucun scanner trouvé</h2>
<ul><li>Allumez le scanner et sortez-le de veille.</li><li>Vérifiez qu'il apparaît dans l'application NAPS2.</li>
<li>Vérifiez le câble, ou que le scanner est sur le même réseau que l'ordinateur, puis cliquez « Réessayer ».</li></ul>
<h2>Le chargeur est vu vide</h2>
<p>Recalez la pile contre le fond, sans agrafe, puis cliquez « Réessayer ».</p>
<h2>L'imprimante ne sort rien</h2>
<p>Regardez la file d'attente dans Paramètres → Bluetooth et appareils → Imprimantes et scanners.</p>
<h2>« En ODT » ou l'ajout d'un document échoue</h2>
<p>Installez LibreOffice, puis relancez l'éditeur.</p>
<h2>Journaux utiles pour demander de l'aide</h2>
<p>Dossier REGLAGES : scan.log (numérisation), redressement.log, impression.log.</p>
<h1>Licence</h1>
<p>Logiciel libre sous licence GNU GPL version 3. Code d'origine : github.com/Joffrey-Libre/Editeur-PDF-avance. Les
outils livrés gardent leurs licences (voir LICENCES-ET-SOURCES.md dans le dossier d'installation). Ce mode d'emploi est
adapté de celui de l'auteur. Ses captures d'écran ont été faites sous Linux avec des documents fictifs : l'habillage des
fenêtres diffère sous Windows.</p>
"""

# (début du passage de l'auteur, nouveau passage entier). Un début introuvable arrête le script.
BLOCS = [
    ("<li>Double-clic sur l", "<li>Ouvrez le menu Démarrer et cliquez sur « Éditeur de PDF avancé » : l'éditeur demande "
     "d'abord ce que vous voulez faire (ouvrir un fichier existant ou créer un nouveau document).</li>"),
    ("<li>Avec un ou plusieurs fichiers", "<li>Avec des fichiers déjà choisis : glissez-les depuis l'Explorateur sur la "
     "fenêtre. Plusieurs fichiers (PDF, images) arrivent dans l'ordre, prêts à être réordonnés.</li>"),
    ("<tr><td>Ajouter des pages", "<tr><td>Ajouter des pages</td><td>« Ajouter » : un PDF, des images ou un document "
     "(docx, odt, txt ; LibreOffice requis pour docx et odt). On peut aussi glisser des fichiers depuis l'Explorateur, ou "
     "les copier (Ctrl + C) puis faire Ctrl + V dans l'éditeur. Une capture d'écran (Windows + Maj + S) se colle de même et "
     "devient une page.</td></tr>"),
    ("<tr><td>Numériser", "<tr><td>Numériser</td><td>« Scanner » : numérisation directe par NAPS2 ; l'éditeur mémorise le "
     "scanner choisi.</td></tr>"),
    ("<li><b>Courriel", "<li><b>Courriel</b> : ouvre un message dans votre messagerie et le dossier contenant le PDF "
     "préparé. Glissez ce PDF dans le message, choisissez le destinataire et envoyez.</li>"),
    ("<li>La <b>qualité d", "<li>La qualité, le type de papier et le sans-bordure se règlent dans « Plus d'options… ».</li>"),
]
MOTS = [("~/.config/dolphin-scripts/", REGLAGES), ("dans Dolphin", "dans l'Explorateur"),
        ("dans l'AppImage", "avec l'éditeur"), ("SANE", "NAPS2"),
        (", Ouvrir avec Okular ou Fermer", " ou Fermer")]
RETIRES = ("Ajouter un scanner réseau",)


def adapter(html, manques):
    for debut, nouveau in BLOCS:
        balise, texte = re.match(r"<(\w+)>(.*)", debut, re.S).groups()
        nu = lambda h: re.sub(r"<[^>]+>", "", h)     # comparaison sans la mise en forme (<b>…)
        for m in re.finditer(r"<%s\b[^>]*>(?:(?!</?%s\b).)*</%s>" % (balise, balise, balise), html, re.S):
            if nu(m.group(0)).startswith(nu(texte)):
                html = html[:m.start()] + nouveau + html[m.end():]
                break
        else:
            manques.append(debut)
    for phrase in RETIRES:
        html = re.sub(r"<li>(?:(?!</li>).)*?%s(?:(?!</li>).)*</li>" % re.escape(phrase), "", html, flags=re.S)
    for ancien, nouveau in MOTS:
        html = html.replace(ancien, nouveau)
    return html


def image(m):
    """Capture intégrée au document (et non liée), à la largeur de la page."""
    donnees = base64.b64encode(Path(ICI, m.group(1)).read_bytes()).decode()
    return '<img width="600" src="data:image/png;base64,%s"' % donnees


def main():
    corps = contenu_editeur.corps(projet.VERSION_EDITION, "")[0]
    sections = dict(re.findall(r'<section class="chap" id="([\w-]+)">(.*?)</section>', corps, re.S))
    manques = []
    texte = adapter("".join(sections[c] for c in CHAPITRES), manques)
    if manques:
        sys.exit("Passages de l'auteur introuvables : " + " | ".join(manques))
    # la légende passe sous la capture, et non à côté
    texte = re.sub(r"<figcaption>(.*?)</figcaption>", r"<br><i>\1</i>", texte, flags=re.S)
    texte = re.sub(r"<figure[^>]*>(.*?)</figure>", r"<p>\1</p>", texte, flags=re.S)
    texte = INSTALLER.replace("VERSION", projet.VERSION_EDITION) + texte + FIN.replace("REGLAGES", REGLAGES)
    texte = re.sub(r"<a [^>]*>[^<]*Sommaire</a>|</?section[^>]*>|</?a\b[^>]*>", "", texte)
    texte = re.sub(r'<img src="([^"]+)"', image, texte)
    html = ('<html><head><meta charset="utf-8"><style>body{font-family:Calibri;font-size:11pt}'
            'h1{color:#1a4f7a;page-break-before:always}h2{color:#1a4f7a}figcaption{font-style:italic;font-size:9pt}'
            '</style></head><body><p align="center" style="font-size:26pt"><b>Éditeur de PDF avancé</b></p>'
            '<p align="center" style="font-size:16pt">Mode d\'emploi pour Windows — version %s</p><!--sommaire-->%s</body></html>'
            % (projet.VERSION_EDITION, texte))
    sommaire = "".join("<li>%s</li>" % t for t in re.findall(r"<h1[^>]*>(.*?)</h1>", texte))
    html = html.replace("<!--sommaire-->", "<p><b>Sommaire</b></p><ul>%s</ul>" % sommaire)
    lo = office.chemin_libreoffice()
    with tempfile.TemporaryDirectory() as d:
        source = Path(d, NOM + ".html")
        source.write_text(html, encoding="utf-8")
        base = [lo, office.option_profil(d), "--headless"]
        subprocess.run(base + ["--infilter=HTML (StarWriter)", "--convert-to", "odt:writer8", "--outdir", ICI, str(source)],
                       check=True, timeout=300)
        subprocess.run(base + ["--convert-to", "pdf", "--outdir", ICI, os.path.join(ICI, NOM + ".odt")],
                       check=True, timeout=300)


if __name__ == "__main__":
    main()

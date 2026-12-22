# Licences et sources / Licenses and sources

Français d'abord, English below.

## Français

**L'Éditeur de PDF avancé** est un logiciel libre, publié sous licence **GNU GPL version 3** (fichier `LICENSE`). Son code source est celui du dépôt GitHub du projet : <https://github.com/Joffrey-Libre/Editeur-PDF-avance>.

L'AppImage embarque aussi des logiciels libres d'autres auteurs, chacun sous sa propre licence. Tous sont compatibles avec la GPL version 3.

| Composant | Version | Licence |
|---|---|---|
| Python | 3.13 | Licence PSF |
| PyQt6 | 6.12.1 | GPL v3 |
| Qt (bibliothèques fournies avec PyQt6) | 6.12.1 | LGPL v3 |
| PyMuPDF | 2.2 | AGPL v3 (licence double, version AGPL utilisée) |
| pikepdf | 10.16 | MPL 2.0 |
| OCRmyPDF | 17.15 | MPL 2.0 |
| pypdfium2 | 5.14 | BSD-3-Clause et Apache 2.0 |
| Pillow | 13.0 | MIT-CMU |
| Ghostscript | 10.02.1 | AGPL v3 ou ultérieure |
| Poppler (pdftotext, pdftoppm…) | 24.02 | GPL v2 ou v3 |
| qpdf | 11.9 | Apache 2.0 |
| ImageMagick | 6.9.12 | Licence ImageMagick |
| Tesseract | 5.3.4 | Apache 2.0 |
| Leptonica | 1.82 | Licence Leptonica (de type BSD) |
| Données de langues de Tesseract | 4.1.0 | Apache 2.0 |

Les autres bibliothèques Python embarquées (cryptography, lxml, pydantic, fontTools, img2pdf, pdfminer.six, psutil, Pygments…) sont chacune sous leur propre licence libre ; le détail se lit dans la fiche de chaque paquet sur <https://pypi.org>.

### Où trouver les sources

- **Ghostscript, Poppler, qpdf, ImageMagick, Tesseract, Leptonica et les données de langues** viennent des paquets d'Ubuntu 24.04 (« noble »). Leurs sources sont dans les archives d'Ubuntu : <https://archive.ubuntu.com/ubuntu/pool/> (recherche par nom de paquet source : <https://packages.ubuntu.com/source/noble/>).
- **Python** : <https://www.python.org/downloads/source/>.
- **Les bibliothèques Python** (PyQt6, PyMuPDF, pikepdf, OCRmyPDF, pypdfium2, Pillow…) : sur <https://pypi.org>, qui renvoie au dépôt de chaque projet.
- **Si vous ne trouvez pas le source d'un composant**, demandez-le dans un ticket du dépôt du projet : il sera mis à disposition.

LibreOffice, SANE et CUPS ne sont **pas** inclus : l'assistant du premier lancement peut les installer depuis les dépôts de votre distribution.

Ce logiciel est distribué dans l'espoir qu'il soit utile, mais **sans aucune garantie**.

### Version Windows (portage non officiel)

Les sources de la version Windows sont celles du dépôt qui distribue l'installeur. L'installeur embarque :

| Composant | Version | Licence |
|---|---|---|
| Python | 3.13.9 | PSF |
| PyQt6 | 6.12.1 | GPL v3 |
| Qt (PyQt6) | 6.12.1 | LGPL v3 |
| PyMuPDF | 1.28.0 | AGPL v3 |
| pikepdf | 10.18.5 | MPL 2.0 |
| OCRmyPDF | 17.15.1 | MPL 2.0 |
| pypdfium2 | 5.15.2 | BSD-3-Clause / Apache 2.0 |
| Pillow | 13.0.0 | MIT-CMU |
| img2pdf | 0.6.3 | LGPL v3 |
| fpdf2 | 2.9.0 | LGPL v3 |
| Ghostscript | 10.08.1 | AGPL v3 |
| Poppler | 26.09.0 | GPL v2 / v3 |
| qpdf | 12.4.3 | Apache 2.0 |
| ImageMagick | 7.1.2-38 | ImageMagick License |
| Tesseract | 5.5.3 | Apache 2.0 |
| Leptonica | 1.87.0 | Leptonica (BSD) |
| Tesseract data (fra, eng, osd) | - | Apache 2.0 |

Sources des composants :

- Python : <https://www.python.org/downloads/source/>
- Ghostscript : <https://github.com/ArtifexSoftware/ghostpdl-downloads/releases>
- Poppler : <https://poppler.freedesktop.org/> (Windows : <https://github.com/oschwartz10612/poppler-windows>)
- qpdf : <https://github.com/qpdf/qpdf/releases>
- ImageMagick : <https://github.com/ImageMagick/ImageMagick> (Windows : <https://github.com/ImageMagick/Windows>)
- Tesseract : <https://github.com/tesseract-ocr/tesseract> (Windows : <https://github.com/UB-Mannheim/tesseract>)
- Leptonica : <https://github.com/DanBloomberg/leptonica>
- Tesseract data : <https://github.com/tesseract-ocr/tessdata_fast>
- PyQt6, PyMuPDF, pikepdf, OCRmyPDF, pypdfium2, Pillow, img2pdf, fpdf2 : <https://pypi.org>

Les DLL d'exécution Microsoft Visual C++ sont redistribuées aux conditions de Microsoft. LibreOffice et NAPS2 ne sont **pas** inclus.

## English

**Advanced PDF Editor** is free software, released under the **GNU GPL version 3** (file `LICENSE`). Its source code is the project's GitHub repository: <https://github.com/Joffrey-Libre/Editeur-PDF-avance>.

The AppImage also bundles free software by other authors, each under its own license. All of them are compatible with the GPL version 3.

| Component | Version | License |
|---|---|---|
| Python | 3.13 | PSF License |
| PyQt6 | 6.12.1 | GPL v3 |
| Qt (libraries shipped with PyQt6) | 6.12.1 | LGPL v3 |
| PyMuPDF | 2.2 | AGPL v3 (dual license, the AGPL version is used) |
| pikepdf | 10.16 | MPL 2.0 |
| OCRmyPDF | 17.15 | MPL 2.0 |
| pypdfium2 | 5.14 | BSD-3-Clause and Apache 2.0 |
| Pillow | 13.0 | MIT-CMU |
| Ghostscript | 10.02.1 | AGPL v3 or later |
| Poppler (pdftotext, pdftoppm…) | 24.02 | GPL v2 or v3 |
| qpdf | 11.9 | Apache 2.0 |
| ImageMagick | 6.9.12 | ImageMagick License |
| Tesseract | 5.3.4 | Apache 2.0 |
| Leptonica | 1.82 | Leptonica license (BSD-like) |
| Tesseract language data | 4.1.0 | Apache 2.0 |

The other bundled Python libraries (cryptography, lxml, pydantic, fontTools, img2pdf, pdfminer.six, psutil, Pygments…) are each under their own free license; the details are on each package's page on <https://pypi.org>.

### Where to find the sources

- **Ghostscript, Poppler, qpdf, ImageMagick, Tesseract, Leptonica and the language data** come from Ubuntu 24.04 ("noble") packages. Their sources are in the Ubuntu archive: <https://archive.ubuntu.com/ubuntu/pool/> (search by source package name: <https://packages.ubuntu.com/source/noble/>).
- **Python**: <https://www.python.org/downloads/source/>.
- **The Python libraries** (PyQt6, PyMuPDF, pikepdf, OCRmyPDF, pypdfium2, Pillow…): on <https://pypi.org>, which links to each project's repository.
- **If you cannot find the source of a component**, ask for it in an issue on the project's repository: it will be made available.

LibreOffice, SANE and CUPS are **not** included: the first-launch assistant can install them from your distribution's repositories.

This software is distributed in the hope that it will be useful, but **without any warranty**.

### Windows version (unofficial port)

The sources of the Windows version are those of the repository that distributes the installer. The installer bundles:

| Component | Version | License |
|---|---|---|
| Python | 3.13.9 | PSF |
| PyQt6 | 6.12.1 | GPL v3 |
| Qt (PyQt6) | 6.12.1 | LGPL v3 |
| PyMuPDF | 1.28.0 | AGPL v3 |
| pikepdf | 10.18.5 | MPL 2.0 |
| OCRmyPDF | 17.15.1 | MPL 2.0 |
| pypdfium2 | 5.15.2 | BSD-3-Clause / Apache 2.0 |
| Pillow | 13.0.0 | MIT-CMU |
| img2pdf | 0.6.3 | LGPL v3 |
| fpdf2 | 2.9.0 | LGPL v3 |
| Ghostscript | 10.08.1 | AGPL v3 |
| Poppler | 26.09.0 | GPL v2 / v3 |
| qpdf | 12.4.3 | Apache 2.0 |
| ImageMagick | 7.1.2-38 | ImageMagick License |
| Tesseract | 5.5.3 | Apache 2.0 |
| Leptonica | 1.87.0 | Leptonica (BSD) |
| Tesseract data (fra, eng, osd) | - | Apache 2.0 |

Component sources:

- Python : <https://www.python.org/downloads/source/>
- Ghostscript : <https://github.com/ArtifexSoftware/ghostpdl-downloads/releases>
- Poppler : <https://poppler.freedesktop.org/> (Windows : <https://github.com/oschwartz10612/poppler-windows>)
- qpdf : <https://github.com/qpdf/qpdf/releases>
- ImageMagick : <https://github.com/ImageMagick/ImageMagick> (Windows : <https://github.com/ImageMagick/Windows>)
- Tesseract : <https://github.com/tesseract-ocr/tesseract> (Windows : <https://github.com/UB-Mannheim/tesseract>)
- Leptonica : <https://github.com/DanBloomberg/leptonica>
- Tesseract data : <https://github.com/tesseract-ocr/tessdata_fast>
- PyQt6, PyMuPDF, pikepdf, OCRmyPDF, pypdfium2, Pillow, img2pdf, fpdf2 : <https://pypi.org>

The Microsoft Visual C++ runtime DLLs are redistributed under Microsoft's terms. LibreOffice and NAPS2 are **not** included.

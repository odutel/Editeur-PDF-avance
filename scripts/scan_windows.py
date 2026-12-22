"""« scanimage » pour Windows : mêmes arguments et mêmes sorties que SANE, mais la numérisation est faite par la
console de NAPS2 (pilotes WIA, TWAIN, eSCL). L'éditeur l'appelle comme il appelle scanimage sous Linux."""
import glob
import os
import subprocess
import sys

NAPS2 = os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "NAPS2", "NAPS2.Console.exe")
PILOTES = ("wia", "twain", "escl")
SOURCES = {"Flatbed": "glass", "ADF": "feeder", "ADF Duplex": "duplex"}
MODES = {"Color": "color", "Gray": "gray", "Lineart": "bw"}


def naps2(*args):
    r = subprocess.run([NAPS2, *args], capture_output=True, text=True, errors="replace",
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, r.stdout, r.stderr


def lister():
    """Lignes au format « scanimage -L »."""
    lignes = []
    for pilote in PILOTES:
        code, out, _err = naps2("--listdevices", "--driver", pilote)
        if code:
            continue
        for nom in filter(None, (l.strip() for l in out.splitlines())):
            if "'" not in nom:
                lignes.append("device `%s:%s' is a %s" % (pilote, nom, nom.removeprefix("TW-")))
    return lignes


def capacites(nom):
    """Sources annoncées par Windows (WIA) pour ce scanner. None : il ne répond pas (éteint, hors ligne)."""
    script = ("$ErrorActionPreference = 'Stop'; $m = New-Object -ComObject WIA.DeviceManager; "
              "foreach ($i in $m.DeviceInfos) { if ($i.Properties.Item('Name').Value -eq $env:SCAN_NOM) { "
              "foreach ($p in $i.Connect().Properties) { if ($p.PropertyID -eq 3086) { $p.Value } }; 'vu' } }")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, errors="replace",
                       env=dict(os.environ, SCAN_NOM=nom), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    mots = r.stdout.split()
    if r.returncode or "vu" not in mots:
        return None
    return sources(next((int(m) for m in mots if m.isdigit()), 0))


def sources(bits):
    """Masque WIA : 1 = chargeur, 2 = vitre, 4 = recto-verso ; 0 (rien d'annoncé) : vitre."""
    return [s for s, bit in (("Flatbed", 2), ("ADF", 1), ("ADF Duplex", 4)) if bits & bit] or ["Flatbed"]


def aide(appareil):
    pilote, nom = appareil.split(":", 1)
    liste = capacites(nom.removeprefix("TW-"))
    if liste is None and pilote != "wia":       # TWAIN / eSCL inconnus de Windows : NAPS2 refusera ce qui n'existe pas
        liste = list(SOURCES)
    if liste is None:
        return ""
    return "\n".join(["    --mode Color|Gray|Lineart [Color]",
                      "    --source %s [%s]" % ("|".join(liste), liste[0]),
                      "    --resolution 75|100|150|200|300|600dpi [300]",
                      "    --page-size a4|a5|letter|legal [a4]"])


def arguments(args):
    """Arguments de scanimage -> (arguments de NAPS2, fichiers attendus)."""
    opts = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
    pilote, nom = args[args.index("-d") + 1].split(":", 1)
    if "batch" in opts:
        sortie = opts["batch"].replace("%03d", "$(nnn)")
        attendus = opts["batch"].replace("%03d", "*")
    else:
        sortie = attendus = args[args.index("-o") + 1]
    cmd = ["--noprofile", "--driver", pilote, "--device", nom, "--force", "-o", sortie,
           "--source", SOURCES.get(opts.get("source", "Flatbed"), "glass"),
           "--dpi", opts.get("resolution", "300"), "--bitdepth", MODES.get(opts.get("mode", "Color"), "color"),
           "--pagesize", opts.get("page-size", "a4")]
    return cmd, attendus


def main(args):
    if not os.path.isfile(NAPS2):
        print("NAPS2 est introuvable : installez-le (naps2.com).", file=sys.stderr)
        return 1
    if args == ["-L"]:
        print("\n".join(lister()))
        return 0
    if "--help" in args:
        texte = aide(args[args.index("-d") + 1])
        print(texte or "Le scanner ne répond pas (éteint ou hors ligne ?).", file=sys.stdout if texte else sys.stderr)
        return 0 if texte else 1
    cmd, attendus = arguments(args)
    code, out, err = naps2(*cmd)
    message = (out + err).strip()
    feuilles = glob.glob(attendus.replace("[", "[[]"))
    if feuilles and not code:
        return 0
    if "feeder" in message.lower() or "chargeur" in message.lower():
        message += "\nDocument feeder out of documents"
    print(message or "NAPS2 n'a rien numérisé.", file=sys.stderr)
    return code or 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

# Une exception COM sans gravité de Windows ne doit pas faire croire à un arrêt brutal au lancement suivant.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import signalement, plateforme
ok = lambda c, t: print(("OK  " if c else "ÉCHEC"), t)
com = "Windows fatal exception: code 0x8001010d\n\nCurrent thread 0x1 (most recent call first):\n  File \"x.py\", line 1 in f\n"
ok(signalement.vrai_plantage(com) is (not plateforme.WINDOWS), "exception COM seule : ignorée sous Windows")
ok(signalement.vrai_plantage(com + "Windows fatal exception: access violation\n"), "vrai plantage après une exception COM : signalé")
ok(signalement.vrai_plantage("Fatal Python error: Segmentation fault\n"), "faute de segmentation : signalée")
ok(not signalement.vrai_plantage(""), "journal vide : rien")

"""Les langues : mêmes textes partout, appareils reconnus quel que soit leur nom, français inchangé."""
import json
import os
import pathlib
import string
import sys
from datetime import datetime
from types import SimpleNamespace

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(__file__))
import ha_stub  # noqa: E402,F401
from empreinte import labels  # noqa: E402
from empreinte.const import APPLIANCE_TIPS, VEILLE_NAME  # noqa: E402
from empreinte.coordinator import MENAGER_RE, Coordinator  # noqa: E402
from empreinte.engine import KINDS  # noqa: E402
from empreinte.shared import kind_of  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = 0


def check(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"{'OK   ' if ok else 'ÉCHEC'} {label} {detail}")


def home(lang):
    return SimpleNamespace(hass=SimpleNamespace(config=SimpleNamespace(language=lang)))


fields = lambda s: [(f[1], f[2]) for f in string.Formatter().parse(s) if f[1] is not None]
bad = [k for k, v in labels.LABELS.items() if len(v) != len(labels.LANGS) or not all(v)]
check("chaque texte existe dans toutes les langues", not bad, bad)
bad = [(k, v) for k, vs in labels.LABELS.items() if ".day" not in k and ":%" not in k for v in vs if fields(v) != fields(k)]
check("mêmes valeurs à remplir dans toutes les langues", not bad, bad)
t = datetime(2025, 3, 7, 9, 5)
for lang in labels.LANGS:
    labels.text(home(lang), "le {0:%d/%m}", t)
    labels.text(home(lang), "depuis le {0.day} {1} à {0.hour} h {0.minute:02d}", t, "mars")
check("le français garde ses textes", labels.text(home("fr"), "le {0:%d/%m}", t) == "le 07/03"
      and labels.text(home("fr-CA"), "{:.1f} h par jour vers 80 W sans jeu, soit {} € par an", 1.5, 12)
      == "1,5 h par jour vers 80 W sans jeu, soit 12 € par an")
check("pas de réglage de langue : français", labels.text(SimpleNamespace(), "puissance") == "puissance")
check("langue pas encore traduite : anglais", labels.text(home("sv"), "puissance") == "power")
check("un nom choisi par l'utilisateur n'est jamais traduit", labels.appliance_name(home("de"), "Four de Mamie") == "Four de Mamie")
used = [v[0] for v in KINDS.values()] + [x for tip in APPLIANCE_TIPS for x in (tip[0], tip[4], tip[5])] + [VEILLE_NAME]
check("noms et conseils tous traduits", not [u for u in used if u not in labels.LABELS], [u for u in used if u not in labels.LABELS])

wanted = {"Lave-linge": "lave_linge", "Sèche-linge": "seche_linge", "Lave-vaisselle": "lave_vaisselle"}
for fr, names in labels.APPLIANCES.items():
    wrong = [n for n in (fr, *names) if kind_of(n) != wanted.get(fr)]
    check(f"« {fr} » compris dans toutes les langues", not wrong and all(labels.canonical(n) == fr for n in names), wrong)
big = ("Four", "Plaques de cuisson")
wrong = [n for fr, names in labels.APPLIANCES.items() if fr not in wanted for n in (fr, *names) if bool(MENAGER_RE.search(n)) != (fr in big)]
check("four et plaques rangés dans Électroménager, pas les petits appareils", not wrong, wrong)
check("pauses longues pour le lave-vaisselle, courtes pour le sèche-cheveux",
      Coordinator._pause_max("Vaatwasser") == 105 * 60 and Coordinator._pause_max("Wäschetrockner") == 75 * 60
      and Coordinator._pause_max("Haartrockner") == Coordinator._pause_max("Hair dryer") == 10 * 60)
groups = SimpleNamespace(groups={"g1": {"name": "Lave-vaisselle"}, "g2": {"name": "Four de Mamie"}})
check("« Dishwasher » rejoint le lave-vaisselle déjà connu", Coordinator._same_name(groups, "Dishwasher") == "Lave-vaisselle"
      and Coordinator._same_name(groups, "Spa") == "Spa" and Coordinator._same_name(groups, "four de mamie") == "four de mamie")


def leaves(d, path=()):
    for k, v in d.items():
        yield from leaves(v, path + (k,)) if isinstance(v, dict) else [(path + (k,), v)]


files = {p.stem: dict(leaves(json.loads(p.read_text(encoding="utf-8")))) for p in (ROOT / "custom_components/empreinte/translations").glob("*.json")}
check("les écrans de réglage existent dans toutes les langues", {"fr", *labels.LANGS} <= set(files), sorted(files))
bad = [lang for lang, d in files.items() if d.keys() != files["fr"].keys() or not all(d.values())
       or any(fields(v) != fields(files["fr"][k]) for k, v in d.items())]
check("… et ils sont complets", not bad, bad)
print("\nTout est bon" if not fails else f"\n{fails} échec(s)")
sys.exit(1 if fails else 0)

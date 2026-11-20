"""La nuit, la semaine, le simulateur de tarifs, les panneaux solaires et le temps restant d'un programme.

Courbes inventées : une maison qui tire 200 W la nuit et 1 kW de 8 h à 22 h.
Lancer :  python tests/test_bilan_extras.py
"""
import datetime
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
from ha_stub import C, TZ  # noqa: E402

ok_all = True


def check(label, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'OK    ' if cond else 'ÉCHEC '}{label} {detail}")


Co = C.Coordinator
now = datetime.datetime(2026, 3, 16, 10, 0, tzinfo=TZ).timestamp()
hours = [now - k * 3600 for k in range(14 * 24, 0, -1)]
loc = lambda t: datetime.datetime.fromtimestamp(t, TZ).hour  # noqa: E731
house = [(t, 1.0 if 8 <= loc(t) < 22 else 0.2) for t in hours]
frigo = [(t, 0.04) for t in hours]
pc = [(t, (0.3 if t > now - 7 * 86400 else 0.1) if 18 <= loc(t) < 22 else 0.0) for t in hours]
H = {"sensor.maison": house, "sensor.frigo": frigo, "sensor.pc": pc}
label = {"sensor.frigo": "Frigo", "sensor.pc": "PC"}

n = Co._night(H, label, now)
check("La nuit dernière (1 h-5 h) : ce qui tournait, en W", n == [{"nom": "Frigo", "w": 40}], f"({n})")

w = Co._week(H, label, "sensor.maison", now, 0.2)
check("La semaine : chaque ligne, cette semaine et la précédente", [r["nom"] for r in w["lignes"]] == ["PC", "Frigo"]
      and w["lignes"][0]["kwh"] == 8.4 and w["lignes"][0]["kwh_avant"] == 2.8, f"({w['lignes']})")
check("… ce qui a le plus augmenté", w["hausse"] and w["hausse"]["nom"] == "PC")
check("… et la maison", w["maison_kwh"] == round(7 * (14 * 1.0 + 10 * 0.2), 1) and w["evolution"] == 0, f"({w['maison_kwh']}, {w['evolution']})")

t = Co._tariffs(house, 0.2016)
check("Tarifs : la part en heures creuses (22 h-6 h)", t["part_hc"] == round(8 * 0.2 / (14 + 10 * 0.2) * 100), f"({t})")
check("… le tarif unique vaut la consommation × le prix", abs(t["base"] - round(16 * 365 * 0.2016)) <= 1)
check("… et heures creuses / Tempo sont calculées aux prix réglementés", t["hphc"] > 0 and t["tempo"] > 0)

flat = [500] * 24
s = Co._solar(3.2, 44.0, flat, 0.22)
check("Solaire : 3,2 kWc dans le Sud produisent ~4 200 kWh par an", 4000 <= s["production_kwh"] <= 4400, f"({s['production_kwh']} kWh)")
check("… la maison en consomme une partie directement, le reste est revendu",
      0 < s["autoconso_kwh"] < s["production_kwh"] and s["surplus_kwh"] == s["production_kwh"] - s["autoconso_kwh"],
      f"({s['autoconso_kwh']} autoconsommés, {s['surplus_kwh']} revendus)")
check("… la production du mois heure par heure : rien la nuit, le maximum en milieu de journée",
      s["heures_mois"][2] == 0 and max(s["heures_mois"]) == max(s["heures_mois"][11:16]))
check("Pas de panneaux (0 kWc) : rien", Co._solar(0, 44.0, flat, 0.22) is None)
check("Plus au nord, moins de production", Co._solar(3.2, 49.0, flat, 0.22)["production_kwh"] < s["production_kwh"])

sp = C.SharedPlugs([{"entity": "sensor.prise", "names": ["Lave-linge", "Sèche-linge"]}])
check("Temps restant : rien tant qu'on ne connaît qu'un programme", sp.usual_s("sensor.prise", "Lave-linge") is None)
for i, d in enumerate((5400, 6000, 5700)):
    sp.runs.append({"id": f"p{i}", "plug": "sensor.prise", "start": i * 86400, "end": i * 86400 + d, "name": "Lave-linge"})
check("… puis la durée habituelle (médiane) de ses programmes", sp.usual_s("sensor.prise", "Lave-linge") == 5700)

print("\nTout est bon" if ok_all else "\nIl y a des échecs")
sys.exit(0 if ok_all else 1)

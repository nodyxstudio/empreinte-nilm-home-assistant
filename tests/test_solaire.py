"""Panneaux solaires avec PVGIS : production heure par heure confrontée à la consommation, heure par heure.

Réponse PVGIS inventée (même format que l'API « seriescalc ») : deux années, l'une ensoleillée, l'autre deux fois moins.
Lancer :  python tests/test_solaire.py
"""
import datetime
import json
import math
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "custom_components", "empreinte"))
import solar as S  # noqa: E402

ok_all = True


def check(label, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'OK    ' if cond else 'ÉCHEC '}{label} {detail}")


def fake_pvgis(years):
    rows = []
    for y, k in years:
        t = datetime.datetime(y, 1, 1, tzinfo=datetime.timezone.utc)
        while t.year == y:
            h = t.hour + 1                                   # heure de Paris en hiver (UTC+1)
            p = max(0.0, math.sin(math.pi * (h - 7) / 11)) * 800 * k if 7 < h < 18 else 0.0
            rows.append({"time": t.strftime("%Y%m%d:%H10"), "P": round(p, 2)})
            t += datetime.timedelta(hours=1)
    return json.dumps({"inputs": {"meteo_data": {"radiation_db": "TEST", "year_min": years[0][0], "year_max": years[-1][0]},
                                  "mounting_system": {"fixed": {"slope": {"value": 30}, "azimuth": {"value": 0}}}},
                       "outputs": {"hourly": rows}})


pv = S.parse_pvgis(fake_pvgis([(2019, 1.0), (2020, 0.5)]), "Europe/Paris")
check("PVGIS lu : une série par année, 8 760 heures (le 29 février mis de côté)",
      sorted(pv["years"]) == ["2019", "2020"] and all(len(v) == 8760 for v in pv["years"].values()))
jan1_noon = S.slot(datetime.datetime(2019, 1, 1, 13))
check("Heures UTC remises à l'heure de Paris (13 h locale = 12 h UTC)", pv["years"]["2019"][jan1_noon] > 700,
      f"({pv['years']['2019'][jan1_noon]} W)")
check("… et rien la nuit", pv["years"]["2019"][S.slot(datetime.datetime(2019, 1, 1, 2))] == 0)

cons = [(datetime.datetime(2026, 1, 5) + datetime.timedelta(hours=h), 0.5) for h in range(24 * 21)]    # 3 semaines à 500 W
s = S.simulate(pv, 3.0, cons, 0.20, 0.01, datetime.date(2026, 1, 20))
y = s["annee"]
check("Une année type : 12 mois", len(y) == 12 and y[0]["mois"] == "janvier")
check("Production = moyenne des années, × la puissance", abs(s["production_kwh"] - round(sum(sum(v) for v in pv["years"].values()) / 2 * 3 / 1000)) <= 1,
      f"({s['production_kwh']} kWh)")
check("… avec l'écart entre la plus mauvaise et la meilleure année", s["production_min"] < s["production_max"])
check("Autoconsommé + revendu = produit, chaque mois", all(abs(m["autoconso_kwh"] + m["surplus_kwh"] - m["production_kwh"]) <= 0.2 for m in y))
check("Jamais plus autoconsommé que consommé ni que produit", all(m["autoconso_kwh"] <= min(m["conso_kwh"], m["production_kwh"]) + 0.1 for m in y))
check("Les années nuageuses comptent vraiment (pas seulement une journée moyenne)",
      s["autoconso_kwh"] < sum(min(0.5, sum(v[k] for v in pv["years"].values()) / 2 * 3 / 1000) for k in range(8760)))
check("Gains : autoconsommé × prix du kWh + surplus × prix de revente",
      abs(s["gain_eur"] - round(s["autoconso_kwh"] * 0.20 + s["surplus_kwh"] * 0.01)) <= 2, f"({s['gain_eur']} €)")
check("Les mois et semaines déjà mesurés, heure par heure", [m["mois"] for m in s["mois_mesures"]] == ["2026-01"]
      and len(s["semaines"]) == 3, f"({[w['semaine'] for w in s['semaines']]})")
check("Janvier est « mesuré », les autres mois prennent la conso du mois mesuré le plus proche", y[0]["mesure"] and not y[6]["mesure"]
      and abs(y[6]["conso_kwh"] - 0.5 * 24 * 31) < 1)
check("Moyennes par jour et par mois", s["par_jour_kwh"] == round(s["production_kwh"] / 365, 1) and s["par_mois_eur"] > 0)
check("La journée type du mois, heure par heure (pour le graphique)", len(s["heures_mois"]) == 24 and s["heures_mois"][3] == 0
      and max(s["heures_mois"]) == max(s["heures_mois"][11:15]))
check("Pas de panneaux, ou pas encore de données PVGIS : rien", S.simulate(pv, 0, cons, 0.2, 0.01, datetime.date(2026, 1, 1)) is None
      and S.simulate({}, 3, cons, 0.2, 0.01, datetime.date(2026, 1, 1)) is None)

print("\nTout est bon" if ok_all else "\nIl y a des échecs")
sys.exit(0 if ok_all else 1)

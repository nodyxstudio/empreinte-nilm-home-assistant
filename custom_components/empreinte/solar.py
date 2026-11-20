"""Panneaux solaires : production heure par heure (PVGIS) confrontée à la vraie consommation de la maison.

PVGIS (Commission européenne, https://re.jrc.ec.europa.eu/pvg_tools) donne la production d'une installation, heure par
heure, sur plusieurs années d'ensoleillement mesuré par satellite. Pour chaque heure de consommation, on regarde ce que
les panneaux auraient produit à cette même heure (même jour de l'année) chacune de ces années : ce que la maison en
consomme directement (le plus petit des deux), le surplus revendu, et on fait la moyenne sur les années. Les jours
nuageux comptent donc vraiment, pas seulement une journée moyenne.

Une année « type » : les mois déjà mesurés utilisent leur vraie consommation heure par heure ; les autres, la
consommation moyenne de chaque heure de la journée observée jusqu'ici (le mois le plus proche s'il existe).
"""
from __future__ import annotations

import datetime
import json
from zoneinfo import ZoneInfo

DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
START = [sum(DAYS[:m]) for m in range(12)]
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
          "décembre"]


def slot(dt: datetime.datetime) -> int | None:
    """Heure de l'année (0..8759) d'une date locale ; le 29 février n'a pas de place."""
    if dt.month == 2 and dt.day == 29:
        return None
    return (START[dt.month - 1] + dt.day - 1) * 24 + dt.hour


def parse_pvgis(raw: bytes | str, tz: str) -> dict:
    """Réponse « seriescalc » de PVGIS (1 kWc, heures UTC) -> {année: [W par kWc pour chaque heure locale de l'année]}."""
    data = json.loads(raw)
    zone = ZoneInfo(tz)
    years: dict[int, list[float]] = {}
    for row in data["outputs"]["hourly"]:
        t = datetime.datetime.strptime(row["time"], "%Y%m%d:%H%M").replace(minute=0, tzinfo=datetime.timezone.utc)
        loc = t.astimezone(zone)
        k = slot(loc)
        if k is None:
            continue
        y = years.setdefault(t.year, [0.0] * 8760)
        y[k] += float(row.get("P") or 0)                # deux heures UTC peuvent tomber sur la même heure locale (octobre)
    inp = data.get("inputs", {})
    met = inp.get("meteo_data", {})
    fixed = inp.get("mounting_system", {}).get("fixed", {})
    return {"years": {str(y): [round(v, 1) for v in vals] for y, vals in years.items() if sum(vals) > 0},
            "base": f"{met.get('radiation_db', 'PVGIS')} {met.get('year_min', '')}-{met.get('year_max', '')}".strip(),
            "angle": fixed.get("slope", {}).get("value"), "aspect": fixed.get("azimuth", {}).get("value")}


def simulate(pv: dict, kwc: float, cons: list[tuple[datetime.datetime, float]], price: float, sell: float,
             today: datetime.date) -> dict | None:
    """pv : parse_pvgis(...) ; cons : [(heure locale, kWh consommés pendant l'heure)] ; price / sell : €/kWh.

    Retourne l'année type (12 mois), les semaines et les mois déjà mesurés, et les moyennes."""
    years = [v for v in (pv or {}).get("years", {}).values()]
    if not years or not kwc:
        return None
    n = len(years)
    per_slot = [sum(y[k] for y in years) / n * kwc / 1000 for k in range(8760)]      # kWh moyens pour chaque heure

    def at(k, c):
        """Autoconsommé et surplus moyens (sur les années) pour une heure consommant c kWh."""
        a = sum(min(c, y[k] * kwc / 1000) for y in years) / n
        return a, per_slot[k] - a

    # 1. ce qui est déjà mesuré : heure par heure
    weeks, months, prof, prof_m = {}, {}, [[0.0, 0] for _ in range(24)], {}
    for dt, c in cons:
        k = slot(dt)
        if k is None or c is None or c < 0:
            continue
        a, s = at(k, c)
        iso = dt.isocalendar()
        for key, bag in ((f"{iso[0]}-S{iso[1]:02d}", weeks), (f"{dt.year}-{dt.month:02d}", months)):
            b = bag.setdefault(key, {"conso": 0.0, "prod": 0.0, "auto": 0.0, "surplus": 0.0, "debut": dt.date().isoformat(), "heures": 0})
            b["conso"] += c
            b["prod"] += per_slot[k]
            b["auto"] += a
            b["surplus"] += s
            b["heures"] += 1
        prof[dt.hour][0] += c
        prof[dt.hour][1] += 1
        pm = prof_m.setdefault(dt.month, [[0.0, 0] for _ in range(24)])
        pm[dt.hour][0] += c
        pm[dt.hour][1] += 1
    avg = [s / c if c else 0.0 for s, c in prof]

    def money(b):
        return {"production_kwh": round(b["prod"], 1), "conso_kwh": round(b["conso"], 1), "autoconso_kwh": round(b["auto"], 1),
                "surplus_kwh": round(b["surplus"], 1), "eco_eur": round(b["auto"] * price, 2), "vente_eur": round(b["surplus"] * sell, 2),
                "gain_eur": round(b["auto"] * price + b["surplus"] * sell, 2),
                "couverture": round(b["auto"] / b["conso"] * 100) if b["conso"] else 0}

    measured_months = [{"mois": k, **money(b)} for k, b in sorted(months.items())]
    measured_weeks = [{"semaine": k, "du": b["debut"], **money(b)} for k, b in sorted(weeks.items())]

    # 2. une année type, mois par mois
    def profile(m):
        pm = prof_m.get(m)
        if pm and sum(c for _, c in pm) >= 7 * 24:               # au moins une semaine mesurée ce mois-là
            return [s / c if c else 0.0 for s, c in pm]
        near = sorted((min(abs(m - x), 12 - abs(m - x)), x) for x, v in prof_m.items() if sum(c for _, c in v) >= 7 * 24)
        if near:
            return [s / c if c else 0.0 for s, c in prof_m[near[0][1]]]
        return avg

    year = []
    for m in range(1, 13):
        p = profile(m)
        b = {"conso": 0.0, "prod": 0.0, "auto": 0.0, "surplus": 0.0}
        for d in range(DAYS[m - 1]):
            for h in range(24):
                k = (START[m - 1] + d) * 24 + h
                a, s = at(k, p[h])
                b["conso"] += p[h]
                b["prod"] += per_slot[k]
                b["auto"] += a
                b["surplus"] += s
        year.append({"mois": MONTHS[m - 1], "num": m, "mesure": m in prof_m and sum(c for _, c in prof_m[m]) >= 7 * 24, **money(b)})
    tot = {k: sum(x[k] for x in year) for k in ("production_kwh", "conso_kwh", "autoconso_kwh", "surplus_kwh", "eco_eur", "vente_eur", "gain_eur")}
    by_year = [sum(y) * kwc / 1000 for y in years]
    best = max(year, key=lambda x: x["production_kwh"])
    worst = min(year, key=lambda x: x["production_kwh"])
    m_now = today.month
    day_curve = [round(sum(per_slot[(START[m_now - 1] + d) * 24 + h] for d in range(DAYS[m_now - 1])) / DAYS[m_now - 1] * 1000)
                 for h in range(24)]
    return {
        "kwc": kwc, "source": f"PVGIS ({pv.get('base', '')}), {n} années d'ensoleillement mesuré par satellite",
        "inclinaison": pv.get("angle"), "orientation": pv.get("aspect"),
        "production_kwh": round(tot["production_kwh"]), "production_min": round(min(by_year)), "production_max": round(max(by_year)),
        "autoconso_kwh": round(tot["autoconso_kwh"]), "surplus_kwh": round(tot["surplus_kwh"]),
        "taux_autoconso": round(tot["autoconso_kwh"] / tot["production_kwh"] * 100) if tot["production_kwh"] else 0,
        "couverture": round(tot["autoconso_kwh"] / tot["conso_kwh"] * 100) if tot["conso_kwh"] else 0,
        "eco_eur": round(tot["eco_eur"]), "vente_eur": round(tot["vente_eur"]), "gain_eur": round(tot["gain_eur"]),
        "par_mois_eur": round(tot["gain_eur"] / 12, 2), "par_jour_eur": round(tot["gain_eur"] / 365, 2),
        "par_jour_kwh": round(tot["production_kwh"] / 365, 1),
        "meilleur_mois": best["mois"], "moins_bon_mois": worst["mois"],
        "prix_achat": price, "prix_vente": sell,
        "annee": year, "mois_mesures": measured_months, "semaines": measured_weeks[-12:],
        "heures_mois": day_curve,
    }

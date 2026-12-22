"""Le prix du kWh, la monnaie et la puissance de l'abonnement : ceux de la maison, jamais des valeurs toutes faites.

Lancer :  python tests/test_prix.py
"""
import asyncio
import os
import sys
import types

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(__file__))
from ha_stub import C, make, stub  # noqa: E402
from empreinte import labels  # noqa: E402
from empreinte.const import CONF_PRICE, CONF_SUPPLY, CONF_SUPPLY_UNIT  # noqa: E402

ok_all = True


def check(label, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'OK    ' if cond else 'ÉCHEC '}{label} {detail}")


PREFS = {}


async def _mgr(hass):
    return types.SimpleNamespace(data=PREFS)


async def run_job(f, *a):
    return f(*a)


stub("homeassistant.components")
stub("homeassistant.components.energy")
stub("homeassistant.components.energy.data", async_get_manager=_mgr)
states, saved = {}, []
co = make()
co.entry = types.SimpleNamespace(options={"measured": ["sensor.pc"]}, data={}, entry_id="test")
co.hass = types.SimpleNamespace(
    states=types.SimpleNamespace(get=states.get), async_add_executor_job=run_job, config=types.SimpleNamespace(language="fr", currency="EUR"),
    config_entries=types.SimpleNamespace(async_update_entry=lambda entry, options: (saved.append(options), setattr(entry, "options", options))))


def grid(**g):
    PREFS.clear()
    PREFS["energy_sources"] = [{"type": "grid", **g}]
    asyncio.run(co._async_grid())
    return co.price


def sensor(value, unit):
    states["sensor.prix"] = types.SimpleNamespace(state=value, attributes={"unit_of_measurement": unit})


check("Rien n'est réglé : pas de prix inventé", co.price == 0 and co.supply_max == 0)
check("Prix fixe du tableau Énergie", grid(stat_energy_from="sensor.m", number_energy_price=0.31) == 0.31)
check("Ancienne forme du tableau Énergie", grid(flow_from=[{"stat_energy_from": "sensor.m", "number_energy_price": 0.27}]) == 0.27)
sensor("0.19", "EUR/kWh")
check("Prix donné par un capteur", grid(stat_energy_from="sensor.m", entity_energy_price="sensor.prix") == 0.19)
sensor("150", "EUR/MWh")
check("… en MWh", abs(grid(stat_energy_from="sensor.m", entity_energy_price="sensor.prix") - 0.15) < 1e-9)
for bad in ("unavailable", "nan"):
    sensor(bad, "EUR/MWh")
    check(f"… « {bad} » un instant : dernier prix connu", abs(grid(stat_energy_from="sensor.m", entity_energy_price="sensor.prix") - 0.15) < 1e-9)
PREFS.clear()
asyncio.run(co._async_grid())
check("Sans tableau Énergie : pas de prix, pas d'erreur", co.price == 0)

grid(stat_energy_from="sensor.m", number_energy_price=0.31)
asyncio.run(co.async_action({"action": "costs", "price": 0.25, "supply": 9, "unit": "kW"}))
check("Le prix saisi dans le panneau passe avant celui du tableau Énergie", co.price == 0.25 and co.supply_max == 9 and co.supply_unit == "kW")
check("… il est gardé, sans toucher aux autres réglages",
      saved[-1] == {"measured": ["sensor.pc"], CONF_PRICE: 0.25, CONF_SUPPLY: 9, CONF_SUPPLY_UNIT: "kW"}, saved[-1])
st = asyncio.run(co.async_state())["status"]
check("Le panneau reçoit tout", (st["price"], st["price_auto"], st["price_set"], st["currency"], st["supply"], st["supply_unit"])
      == (0.25, 0.31, 0.25, "EUR", 9, "kW"))
asyncio.run(co.async_action({"action": "costs", "price": None, "supply": None, "unit": "kW"}))
check("Vidés : retour au tableau Énergie, plus d'abonnement affiché", co.price == 0.31 and saved[-1] == {"measured": ["sensor.pc"]}
      and asyncio.run(co.async_state())["status"]["supply"] is None)

home = lambda lang, cur: types.SimpleNamespace(hass=types.SimpleNamespace(config=types.SimpleNamespace(language=lang, currency=cur)))
KEY = "{} W jour et nuit, soit {} € par an"
check("Conseils en euros : inchangés", labels.text(home("fr", "EUR"), KEY, 40, 77) == "40 W jour et nuit, soit 77 € par an")
check("… en livres", labels.text(home("en", "GBP"), KEY, 40, 77) == "40 W around the clock, costing £77 per year")
check("… en francs suisses", labels.text(home("fr", "CHF"), KEY, 40, 77) == "40 W jour et nuit, soit 77 CHF par an"
      and labels.text(home("en", "CHF"), KEY, 40, 77).endswith("costing CHF 77 per year"))
Any = type("Any", (), {"__getattr__": lambda self, k: k})()
stub("homeassistant.components.sensor", SensorDeviceClass=Any, SensorEntity=type("SensorEntity", (), {}), SensorStateClass=Any)
stub("homeassistant.const", UnitOfEnergy=Any, UnitOfPower=Any)
stub("homeassistant.helpers.entity", Entity=object)
stub("homeassistant.helpers.device_registry", DeviceInfo=dict)
from empreinte import sensor as sensors  # noqa: E402
co.hass.config.currency = "GBP"
check("Capteurs de coût dans la monnaie de Home Assistant", all(c(co)._attr_native_unit_of_measurement == "GBP" for c in (sensors.RestCost, sensors.FridgeCost, sensors.VeilleCost, sensors.Advice))
      and sensors.LineCost(co, "sensor.pc", "PC")._attr_native_unit_of_measurement == "GBP" and sensors.RestEnergy(co)._attr_native_unit_of_measurement != "GBP")
print("\nTout est bon" if ok_all else "\nÉCHEC")
sys.exit(0 if ok_all else 1)

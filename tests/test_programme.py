"""Programme en cours d'un appareil reconnu sur le compteur (lave-vaisselle) : allumé pendant tout le programme.

Lancer :  python tests/test_programme.py
"""
import enum
import os
import sys
import time
import types

sys.path.insert(0, os.path.dirname(__file__))
sys.stdout.reconfigure(encoding="utf-8")
from ha_stub import make, stub  # noqa: E402


class _Any(enum.Enum):
    RUNNING = "running"
    POWER = "power"
    ENERGY = "energy"
    MONETARY = "monetary"
    MEASUREMENT = "measurement"
    TOTAL = "total"
    TOTAL_INCREASING = "total_increasing"
    WATT = "W"
    KILO_WATT_HOUR = "kWh"


stub("homeassistant.components")
stub("homeassistant.components.binary_sensor", BinarySensorEntity=object, BinarySensorDeviceClass=_Any)
stub("homeassistant.components.sensor", SensorEntity=object, SensorDeviceClass=_Any, SensorStateClass=_Any)
stub("homeassistant.const", UnitOfEnergy=_Any, UnitOfPower=_Any)
stub("homeassistant.helpers.entity", Entity=object)
sys.modules["homeassistant.helpers.device_registry"].DeviceInfo = lambda **k: k
from empreinte.binary_sensor import ProgramRunning  # noqa: E402
from empreinte.sensor import ProgramPower  # noqa: E402

co = make()
co.groups["g7"] = {"id": "g7", "name": "Lave-vaisselle", "status": "nomme", "letter": "V"}
co.cents["g7"] = {"P": 1620, "D": 615, "shape": "plat"}
co.ranking = {"prix": 0.2}
run, pw = ProgramRunning(co, "g7"), ProgramPower(co, "g7")
fails = []


def check(what, ok, more=""):
    print(("OK    " if ok else "ÉCHEC ") + what, more)
    if not ok:
        fails.append(what)


check("Noms des capteurs", run.entity_id == "binary_sensor.empreinte_programme_lave_vaisselle"
      and pw.entity_id == "sensor.empreinte_programme_lave_vaisselle_puissance", f"({run.entity_id}, {pw.entity_id})")
check("Rien en cours : éteint, 0 W", not run.is_on and pw.native_value == 0 and run.extra_state_attributes == {})
now = time.time()
co.tracks = [{"id": "t1", "name": "Lave-vaisselle", "at": now - 3600, "p": 1682, "on": True, "since": now - 60, "on_s": 720,
              "user": False, "planned_end": None}]
check("Chauffe : allumé, sa puissance", run.is_on and pw.native_value == 1682 and run.extra_state_attributes["chauffe"])
co.tracks[0]["on"] = False
a = run.extra_state_attributes
check("Pause entre deux chauffes : toujours en cours, 0 W", run.is_on and pw.native_value == 0 and not a["chauffe"], f"({a})")
check("Depuis combien de temps, et ce qu'il a coûté", a["minutes"] == 60 and a["kwh"] == 0.34 and a["eur"] == 0.07, f"({a})")
co.tracks = []
check("Programme fini : éteint", not run.is_on)

print("\nTout est bon" if not fails else "\nIl y a des échecs")
sys.exit(1 if fails else 0)

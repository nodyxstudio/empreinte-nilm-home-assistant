"""Une séance de cuisson aux plaques : les morceaux sans nom au milieu sont rangés « probable » avec les plaques.

Les plaques montent, baissent, coupent, repartent : chaque morceau a sa puissance et certains ne ressemblent à rien
tout seuls. Un morceau à moins de 15 min d'une séance d'un appareil à puissance variable, dont la puissance reste
dans ce que fait cet appareil, le rejoint (probable, jamais confirmé tout seul). Loin de toute séance, ou hors des
puissances de l'appareil, il reste à trier.

Lancer :  python tests/test_seance.py
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
from ha_stub import C, E, make  # noqa: E402

ok_all = True


def check(label, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(f"{'OK    ' if cond else 'ÉCHEC '}{label} {detail}")


co = make()
co.groups = {"gp": {"id": "gp", "name": "Plaques de cuisson", "status": "nomme"},
             "gc": {"id": "gc", "name": "Cafetière", "status": "nomme"}}
T = 1_800_000_000
k = [0]


def ev(start, dur, p, gid=None, pinned=False):
    k[0] += 1
    prof = [p] * max(1, dur // E.STEP)
    co.rows[k[0]] = {"start": start, "end": start + dur, "base": 300, "prof": prof}
    e = E.Ev(k[0], E.features(prof, 19), gid, pinned)
    co.evs.append(e)
    return e


# des plaques confirmées à des puissances très différentes (doux, moyen, fort), une cafetière toujours pareille
for i, p in enumerate((600, 900, 1500, 2100)):
    ev(T - 86400 * (i + 1), 900, p, "gp", True)
for i in range(4):
    ev(T - 86400 * (i + 1) + 3600, 120, 1250, "gc", True)
seance = ev(T, 900, 800, "gp", True)                      # ce soir : les plaques
milieu = ev(T + 900 + 300, 240, 700)                      # 5 min après : un morceau sans nom
loin = ev(T + 4 * 3600, 240, 700)                         # 4 h plus tard
trop = ev(T + 900 + 600, 200, 4500)                       # juste après, mais bien plus fort que des plaques
co._session_fill()
check("Un morceau au milieu d'une séance de plaques : rangé avec elles", milieu.gid == "gp" and milieu.probable,
      f"({milieu.gid}, probable={milieu.probable})")
check("… loin de toute séance : reste à trier", loin.gid is None)
check("… hors des puissances des plaques : reste à trier", trop.gid is None)
check("La cafetière (puissance toujours la même) n'attire rien de cette façon", all(e.gid != "gc" for e in (milieu, loin, trop)))
milieu.gid, milieu.probable = None, False
milieu.excluded.add("gp")
co._session_fill()
check("« Pas ça » sur les plaques : il n'y est plus jamais remis", milieu.gid is None)

print("\nTout est bon" if ok_all else "\nIl y a des échecs")
sys.exit(0 if ok_all else 1)

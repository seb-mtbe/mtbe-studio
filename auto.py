#!/usr/bin/env python3
"""Publication automatique : publie sur Instagram et Facebook les vidéos VALIDÉES par seb
dont la date et l'heure prévues (heure de Paris) sont arrivées. Jamais sans validation, jamais en pause.
Au plus 2 tentatives par réseau (évite les doublons) ; au-delà de 24 h de retard, rien n'est publié."""
import json, os, subprocess, sys, datetime as dt
from zoneinfo import ZoneInfo
from horaires import prevu
d = json.load(open("data.json", encoding="utf-8"))
if d.get("pause") or os.path.exists("PAUSE"):
    print("En pause : rien n'est publié."); sys.exit(0)
from meta import COMPTES, compte_de, jeton
now = dt.datetime.now(ZoneInfo("Europe/Paris"))
for v in d["videos"]:
    if v.get("statut") not in ("validé", "publié"): continue
    cpt = compte_de(v)
    if not jeton(cpt): print(f"{v['id']} : clé Meta de « {COMPTES[cpt]['nom']} » absente, ignoré."); continue
    nets = [n for n in COMPTES[cpt]["reseaux"] if n in v["legendes"]]
    for net in nets:
        if net in v.get("publie", {}): continue
        when = prevu(v, net)
        if now < when: continue
        if now - when > dt.timedelta(hours=24):
            print(f"{v['id']}-{net} : plus de 24 h de retard, ignoré (à replacer dans le calendrier)."); continue
        n = v.setdefault("echecs", {}).get(net, 0)
        if n >= 2: print(f"{v['id']}-{net} : 2 échecs, abandon (voir le journal)."); continue
        print(f"→ publication {v['id']}-{net}")
        r = subprocess.run([sys.executable, "publier.py", f"{v['id']}-{net}"], env={**os.environ, "DRY_RUN": "0"})
        d2 = json.load(open("data.json", encoding="utf-8"))  # publier.py a pu écrire
        v2 = next(x for x in d2["videos"] if x["id"] == v["id"])
        if net in v2.get("publie", {}): v.setdefault("publie", {})[net] = v2["publie"][net]
        else: v["echecs"][net] = n + 1
        json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if nets and all(n in v.get("publie", {}) for n in nets): v["statut"] = "publié"
json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

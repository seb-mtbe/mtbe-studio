#!/usr/bin/env python3
"""Planning proposé dans l'appli (planning.json). Contrôle l'accord de seb et note la mise en place.
  python3 studio/creation/planning.py verifier ID                      -> publications Metricool à modifier, ou REFUS
  python3 studio/creation/planning.py noter ID commit.txt corps.md     -> planning affiché « en place »
Ne change jamais un planning déjà proposé sous le même identifiant : crée un nouvel « id »."""
import json, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from commun import lance, fusionner
action, ident = sys.argv[1:3]
def accord(d): return d.get("planning", {}).get("id") == ident and d["planning"].get("etat") in ("accepté", "appliqué")
if action == "verifier":
    lance("git", "fetch", "-q", "origin", "main")
    d, p = (json.loads(lance("git", "show", f"origin/main:{f}").stdout) for f in ("data.json", "planning.json"))
    if d.get("pause"): sys.exit("REFUS : tout est en pause.")
    if p["id"] != ident or not accord(d): sys.exit("REFUS : pas d'accord de seb pour ce planning.")
    now = datetime.now(ZoneInfo("Europe/Paris"))
    for x in p["publications"]:
        if "metricool" not in x: continue
        quand = datetime.fromisoformat(f"{x['date']}T{x['heure']}").replace(tzinfo=now.tzinfo)
        if quand < now + timedelta(minutes=10): print(f"DÉJÀ PASSÉ, ne rien modifier : {x['titre']}"); continue
        for n, u in x["metricool"].items():
            print(json.dumps({"reseau": n, "uuid": u, "date": quand.strftime("%Y-%m-%dT%H:%M:%S"), "media": "https://seb-mtbe.github.io/mtbe-studio/" + x["video"], "texte": x["legendes"][n]}, ensure_ascii=False))
    for i in p["tiktok"]:
        v = next((v for v in d["videos"] if v["id"] == i), {})
        if v.get("tiktok", {}).get("etat") == "demandé": print(f"TIKTOK à programmer aussi (voir tiktok.py) : {i} {v.get('video') or v.get('image')}")
elif action == "noter":
    msg, corps = (open(x, encoding="utf-8").read() for x in sys.argv[3:5])
    def change():
        d = json.load(open("data.json", encoding="utf-8"))
        if not accord(d): sys.exit("REFUS : pas d'accord de seb pour ce planning.")
        d["planning"]["etat"] = "appliqué"
        json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); lance("git", "add", "data.json")
    fusionner(change, "Planning en place", msg, corps); print("Noté dans l'appli.")
else: sys.exit("ERREUR : verifier ou noter.")

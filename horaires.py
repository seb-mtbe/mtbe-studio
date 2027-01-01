#!/usr/bin/env python3
"""Heures de publication. Chaque réseau a son heure de pointe (champ « heures » d'une publication, sinon « heure »).
Lancé directement : attend la prochaine publication due, puis déclenche « Publication automatique » à l'heure juste.
Les lancements planifiés de GitHub ont souvent 30 à 90 minutes de retard : on part en avance et on patiente.
N'a pas accès à la clé Meta et ne publie rien lui-même."""
import datetime as dt, json, subprocess, sys, time
from zoneinfo import ZoneInfo
PARIS, AVANCE = ZoneInfo("Europe/Paris"), dt.timedelta(minutes=100)
def prevu(v, net):
    return dt.datetime.fromisoformat(f"{v['date']}T{v.get('heures', {}).get(net) or v['heure']}").replace(tzinfo=PARIS)
def a_venir(d, now):
    if d.get("pause"): return []
    return sorted(q for v in d["videos"] if v.get("statut") == "validé" for n in ("instagram", "facebook")
                  if n in v["legendes"] and n not in v.get("publie", {}) and now < (q := prevu(v, n)) <= now + AVANCE)
def main():
    while True:
        subprocess.run(["git", "fetch", "-q", "origin", "main"], check=True)
        d = json.loads(subprocess.run(["git", "show", "origin/main:data.json"], check=True, capture_output=True, text=True).stdout)
        now = dt.datetime.now(PARIS); dues = a_venir(d, now)
        if not dues: print("Rien à attendre."); return
        reste = (dues[0] - now).total_seconds()
        if reste > 240: time.sleep(min(reste - 120, 600)); continue  # relit régulièrement : seb peut annuler ou déplacer
        print("Départ à", dues[0].strftime("%H:%M"), flush=True); time.sleep(max(0, reste) + 2)
        subprocess.run(["gh", "workflow", "run", "auto.yml", "--ref", "main"], check=True)
if __name__ == "__main__": main()

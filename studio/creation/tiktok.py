#!/usr/bin/env python3
"""TikTok passe par Metricool (outil de l'agent). Ce script contrôle l'accord de seb et note le résultat dans l'appli.
  python3 studio/creation/tiktok.py verifier ID FICHIER          -> affiche texte, date, adresse de la vidéo, ou REFUS
  python3 studio/creation/tiktok.py noter ID ETAT UUID URL commit.txt corps.md   (ETAT : programmé, publié, échec, annulé ; « - » si pas de valeur)"""
import json, sys, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from commun import lance, fusionner
def charge(t): return next((v for v in json.loads(t)["videos"] if v["id"] == ident), None) or sys.exit("REFUS : publication introuvable.")
action, ident = sys.argv[1:3]
if action == "verifier":
    lance("git", "fetch", "-q", "origin", "main"); d = lance("git", "show", "origin/main:data.json").stdout; v = charge(d); t = v.get("tiktok", {}); f = v.get("video") or v.get("image")
    if (v.get("compte") or "mtbe") != "mtbe": sys.exit("REFUS : ce n'est pas une publication MTB Explorer. Le TikTok perso de seb (@mtb.roue.carree) ne passe JAMAIS par la marque Metricool de MTB Explorer : publication à la main.")
    if json.loads(d).get("pause"): sys.exit("REFUS : tout est en pause.")
    if t.get("etat") == "annulation": print("ANNULER dans Metricool, uuid", t.get("uuid", "à retrouver par le texte")); sys.exit()
    if t.get("etat") != "demandé" or t.get("media") != f or sys.argv[3] != f: sys.exit("REFUS : pas d'accord de seb pour ce rendu précis.")
    if not v["legendes"].get("tiktok"): sys.exit("REFUS : pas de légende TikTok.")
    url = "https://seb-mtbe.github.io/mtbe-studio/" + f
    now = datetime.now(ZoneInfo("Europe/Paris")); quand = datetime.fromisoformat(f"{v['date']}T{v.get('heures', {}).get('tiktok') or v['heure']}").replace(tzinfo=now.tzinfo)
    if quand < now + timedelta(minutes=4): quand = now + timedelta(minutes=5)
    print(json.dumps({"date": quand.isoformat(timespec="seconds"), "titre": v["titre"], "texte": v["legendes"]["tiktok"], "media": url, "ia": bool(v.get("ia")) or "voix de synthèse" in v["legendes"]["tiktok"].lower(), "uuid": t.get("uuid")}, ensure_ascii=False, indent=1))
elif action == "noter":
    etat, uuid, url = sys.argv[3:6]; msg, corps = (open(x, encoding="utf-8").read() for x in sys.argv[6:8])
    if etat not in ("programmé", "publié", "échec", "annulé"): sys.exit("ERREUR : état inconnu.")
    def change():
        d = json.load(open("data.json", encoding="utf-8")); v = next(x for x in d["videos"] if x["id"] == ident); t = v.setdefault("tiktok", {})
        t["etat"] = etat
        if uuid != "-": t["uuid"] = uuid
        if url != "-": t["url"] = url
        json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); lance("git", "add", "data.json")
    fusionner(change, f"TikTok {etat} : {ident}", msg, corps); print("Noté dans l'appli.")
else: sys.exit("ERREUR : verifier ou noter.")

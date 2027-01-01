#!/usr/bin/env python3
"""Met à jour les rapports de l'onglet Stats, à partir de la dernière version en ligne.
Usage : python3 studio/creation/analyser.py demande.json message-commit.txt corps-demande-de-fusion.md
demande.json : {"analyse": {"general": {...}, "instagram": {...}, "tiktok": {...}, "facebook": {...}},
                "tiktok": {"abonnes": 3, "videos": [{"titre": "…", "date": "2027-01-02", "vues": 120, "likes": 4, "commentaires": 1, "partages": 0, "duree_moy_s": 3.2}]}}
Chaque bloc d'analyse : constat, sens, decision, controle {date, critere}. Les deux parties sont facultatives."""
import json, re, sys
from datetime import datetime
from zoneinfo import ZoneInfo
from commun import lance, fusionner
RESEAUX = ("general", "instagram", "tiktok", "facebook"); auj = datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d")
def stop(m): sys.exit("ERREUR : " + m)
q = json.load(open(sys.argv[1], encoding="utf-8")); msg, corps = (open(f, encoding="utf-8").read() for f in sys.argv[2:4])
for n, a in q.get("analyse", {}).items():
    if n not in RESEAUX: stop(f"réseau inconnu « {n} ».")
    for c in ("constat", "sens", "decision"):
        t = a.get(c) or stop(f"{n} : « {c} » manque.")
        if len(t) > 420: stop(f"{n} : « {c} » trop long ({len(t)} caractères, 420 au plus).")
        if re.search(r"gratuit|premium", t, re.I): stop(f"{n} : mot interdit par la charte dans « {c} ».")
    k = a.get("controle", {})
    if not k.get("critere") or not re.fullmatch(r"\d{4}-\d\d-\d\d", k.get("date", "")) or k["date"] < auj: stop(f"{n} : contrôle à donner avec une date à venir et un critère chiffré.")
tk = q.get("tiktok", {})
for v in tk.get("videos", []):
    if not v.get("titre") or not re.fullmatch(r"\d{4}-\d\d-\d\d", v.get("date", "")) or not isinstance(v.get("vues"), int): stop("vidéo TikTok : titre, date et vues obligatoires.")
def change():
    if q.get("analyse"):
        try: A = json.load(open("analyse.json", encoding="utf-8"))
        except FileNotFoundError: A = {}
        A = {**A, **q["analyse"], "maj": auj}
        json.dump(A, open("analyse.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if tk:
        S = json.load(open("stats.json", encoding="utf-8")); r = S["reseaux"]["tiktok"]
        if tk.get("abonnes") is not None: r["abonnes"] = [x for x in r["abonnes"] if x["date"] != auj] + [{"date": auj, "valeur": tk["abonnes"]}]
        for v in tk.get("videos", []):
            vieux = next((x for x in r["videos"] if x["date"] == v["date"] and x["titre"][:20] == v["titre"][:20]), None)
            neuf = {"id": "tk-" + v["date"], "format": "Vidéo", **v}
            if vieux: vieux.pop("approx", None); vieux.update({**neuf, "id": vieux["id"]})
            else: r["videos"].append(neuf)
        json.dump(S, open("stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    lance("git", "add", "analyse.json", "stats.json")
if not (q.get("analyse") or tk): stop("rien à enregistrer.")
fusionner(change, "Rapports : analyse du " + auj, msg, corps); print("RAPPORTS À JOUR dans l'onglet Stats.")

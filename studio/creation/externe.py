#!/usr/bin/env python3
"""Reçoit une vidéo PERSO de seb (compte Roue Carrée) venant du projet « compte perso roue caree » et la dépose « à valider ».
Jamais validée ni publiée ici : seb l'approuve dans l'appli (onglet À valider, filtre Roue Carrée). Compte obligatoire, jamais MTB Explorer.
Usage : python3 studio/creation/externe.py demande.json commit.txt corps.md [--essai]
demande.json : {"compte":"roue-carree","titre":"…","fichier":"/chemin/reel.mp4","date":"2027-01-02","heure":"19:00",
                "legendes":{"instagram":"…","tiktok":"…"}}   (tiktok facultatif : reste à publier à la main)"""
import json, os, re, shutil, subprocess, sys, tempfile
from commun import lance, branche_de_travail, fusionner
essai = "--essai" in sys.argv; args = [a for a in sys.argv[1:] if a != "--essai"]
q = json.load(open(args[0], encoding="utf-8"))
def stop(m): sys.exit("REFUS : " + m)
if q.get("compte") != "roue-carree": stop("cet outil ne sert que pour le compte « roue-carree » (le contenu MTB Explorer passe par creer.py).")
for k in ("titre", "fichier", "date", "heure", "legendes"):
    if not q.get(k): stop(f"« {k} » manquant.")
leg = q["legendes"]
if not leg.get("instagram") or set(leg) - {"instagram", "tiktok"}: stop("« legendes » : instagram (obligatoire) et/ou tiktok.")
if not re.fullmatch(r"\d{4}-\d\d-\d\d", q["date"]) or not re.fullmatch(r"\d\d:\d\d", q["heure"]): stop("date AAAA-MM-JJ et heure HH:MM (Paris).")
for n, t in leg.items():
    if re.search(r"yXDGL0|mtbexplorer|mtb explorer|maîtrise ton terrain", t, re.I): stop(f"la légende {n} parle de MTB Explorer : un contenu perso ne mélange pas les marques.")
if not os.path.isfile(q["fichier"]): stop("fichier introuvable.")
pr = json.loads(lance("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", q["fichier"]).stdout)
w, h, dur = pr["streams"][0]["width"], pr["streams"][0]["height"], float(pr["format"]["duration"])
if (w, h) != (1080, 1920) or not 3 <= dur <= 90: stop(f"Reel attendu en 1080×1920, 3 à 90 s (reçu {w}×{h}, {dur:.0f} s).")
if os.path.getsize(q["fichier"]) > 100 * 2**20: stop("fichier de plus de 100 Mo.")
branche_de_travail() if not essai else None
msg, corps = (open(x, encoding="utf-8").read() for x in args[1:3]) if not essai else ("essai", "essai")
def change():
    d = json.load(open("data.json", encoding="utf-8")); n = d.get("dernier", 0) + 1; ident = f"v{n}"
    rel = f"videos/rc-{ident}.mp4"; shutil.copyfile(q["fichier"], rel)
    d["videos"].append({"id": ident, "compte": "roue-carree", "titre": q["titre"], "date": q["date"], "heure": q["heure"], "video": rel, "format": "video",
                        "version": 1, "legendes": leg, "statut": "à valider", "note": ""})
    d["dernier"] = n
    json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not essai: lance("git", "add", "data.json", rel)
    print(f"Ajouté : {ident} ({rel}), compte roue-carree, statut « à valider ».")
if essai: change(); sys.exit()
fusionner(change, f"À valider (perso) : {q['titre']}", msg, corps)

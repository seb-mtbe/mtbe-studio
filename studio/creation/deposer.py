#!/usr/bin/env python3
"""Met en ligne le rendu créé par creer.py, au statut « à valider » (jamais validé, jamais publié ici).
Usage : python3 studio/creation/deposer.py ID message-commit.txt corps-demande-de-fusion.md
Repart toujours de la dernière version en ligne : ne défait ni une validation de seb ni le journal."""
import json, os, sys
from commun import lance, branche_de_travail, fusionner, pointes
ident, msg, corps = sys.argv[1:4]
branche_de_travail()
neuf = next(v for v in json.load(open("data.json", encoding="utf-8"))["videos"] if v["id"] == ident)
rel = neuf.get("image") or neuf["video"]; fichier = open(rel, "rb").read()
if neuf["statut"] != "à valider" or neuf.get("publie"): sys.exit("ERREUR : seul un rendu « à valider » peut être déposé.")
msg, corps = open(msg, encoding="utf-8").read(), open(corps, encoding="utf-8").read()
def change():
    d = json.load(open("data.json", encoding="utf-8"))
    if neuf.get("format") != "story": neuf.setdefault("heures", {n: h for n, h in pointes(d, neuf["date"]).items() if n in neuf["legendes"]})  # heures de pointe par réseau
    i = next((k for k, v in enumerate(d["videos"]) if v["id"] == ident), None)
    if i is None: d["videos"].append(neuf)
    else:
        v = d["videos"][i]
        if v.get("publie") or v["statut"] == "publié": sys.exit("ERREUR : déjà publié entre-temps, crée une nouvelle publication.")
        if v.get("version", 1) >= neuf["version"]: sys.exit("ERREUR : cet identifiant vient d'être pris ou modifié, relance creer.py.")
        if v.get("tiktok", {}).get("etat") in ("demandé", "programmé", "annulation"):
            print("ATTENTION : l'ancienne version est prévue sur TikTok. Remets-la en brouillon dans Metricool, uuid", v["tiktok"].get("uuid", "à retrouver par le texte"))
        d["videos"][i] = neuf
    d["dernier"] = max(d.get("dernier", 0), int(ident[1:]))
    json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(os.path.dirname(rel), exist_ok=True); open(rel, "wb").write(fichier)
    lance("git", "add", "data.json", rel)
n = fusionner(change, f"À valider : {neuf['titre']}", msg, corps)
print(f"EN LIGNE (n° {n}). À écrire dans la réponse :\n<!-- publication:{ident}:{rel} -->")

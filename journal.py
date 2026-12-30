#!/usr/bin/env python3
"""Enregistre le résultat des publications dans la dernière version de data.json, même si seb l'a modifiée entre-temps.
Ne reporte que le journal (publie, echecs, statut « publié ») : jamais une validation. Sans cela, un conflit
ferait oublier une publication déjà faite, et elle repartirait en double."""
import json, subprocess, sys, time
git = lambda *a, ok=True: subprocess.run(["git", *a], check=ok, capture_output=True, text=True)
ici = {v["id"]: v for v in json.load(open("data.json", encoding="utf-8"))["videos"]}
git("config", "user.name", "MTBE Studio"); git("config", "user.email", "noreply@users.noreply.github.com")
for essai in range(8):
    git("fetch", "-q", "origin", "main"); git("reset", "-q", "--hard", "origin/main")
    d = json.load(open("data.json", encoding="utf-8")); change = False
    for v in d["videos"]:
        a = ici.get(v["id"], {})
        if (a.get("video"), a.get("image")) != (v.get("video"), v.get("image")): continue
        for c in ("publie", "echecs"):
            neuf = {**v.get(c, {}), **a.get(c, {})}
            if neuf and neuf != v.get(c): v[c] = neuf; change = True
        if a.get("statut") == "publié" and v["statut"] != "publié": v["statut"] = "publié"; change = True
    if not change: print("Rien à enregistrer."); break
    json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    git("add", "data.json"); git("commit", "-qm", sys.argv[1])
    if git("push", "-q", "origin", "HEAD:main", ok=False).returncode == 0: print("Journal enregistré."); break
    time.sleep(2 + essai)
else: sys.exit("Journal NON enregistré : suspendre les publications et vérifier à la main.")

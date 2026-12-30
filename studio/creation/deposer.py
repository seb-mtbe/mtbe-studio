#!/usr/bin/env python3
"""Met en ligne le rendu créé par creer.py, au statut « à valider » (jamais validé, jamais publié ici).
Usage : python3 studio/creation/deposer.py ID message-commit.txt corps-demande-de-fusion.md
Repart toujours de la dernière version en ligne : ne défait ni une validation de seb ni le journal."""
import json, os, subprocess, sys, time
DEPOT = "repos/seb-mtbe/mtbe-studio"
def lance(*a, ok=True):
    r = subprocess.run(a, capture_output=True, text=True)
    if ok and r.returncode: sys.exit(f"ERREUR {' '.join(a[:4])} : {(r.stderr or r.stdout).strip()[-400:]}")
    return r
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ident, msg, corps = sys.argv[1:4]
branche = lance("git", "branch", "--show-current").stdout.strip()
if not branche or branche == "main": sys.exit("ERREUR : place-toi sur ta branche de travail, pas sur main.")
neuf = next(v for v in json.load(open("data.json", encoding="utf-8"))["videos"] if v["id"] == ident)
rel = neuf.get("image") or neuf["video"]; fichier = open(rel, "rb").read()
if neuf["statut"] != "à valider" or neuf.get("publie"): sys.exit("ERREUR : seul un rendu « à valider » peut être déposé.")
msg, corps = open(msg, encoding="utf-8").read(), open(corps, encoding="utf-8").read()
for essai in range(4):
    lance("git", "remote", "prune", "origin")  # la branche est supprimée en ligne après chaque fusion
    lance("git", "fetch", "-q", "origin", "main"); lance("git", "checkout", "-q", "-f", "-B", branche, "origin/main")
    d = json.load(open("data.json", encoding="utf-8")); i = next((k for k, v in enumerate(d["videos"]) if v["id"] == ident), None)
    if i is None: d["videos"].append(neuf)
    else:
        v = d["videos"][i]
        if v.get("publie") or v["statut"] == "publié": sys.exit("ERREUR : déjà publié entre-temps, crée une nouvelle publication.")
        if v.get("version", 1) >= neuf["version"]: sys.exit("ERREUR : cet identifiant vient d'être pris ou modifié, relance creer.py.")
        d["videos"][i] = neuf
    d["dernier"] = max(d.get("dernier", 0), int(ident[1:]))
    json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(os.path.dirname(rel), exist_ok=True); open(rel, "wb").write(fichier)
    lance("git", "add", "data.json", rel); lance("git", "commit", "-qm", msg); lance("git", "push", "-q", "--force-with-lease", "-u", "origin", branche)
    ouvertes = json.loads(lance("gh", "api", f"{DEPOT}/pulls?state=open&head=seb-mtbe:{branche}").stdout)
    n = ouvertes[0]["number"] if ouvertes else json.loads(lance("gh", "api", f"{DEPOT}/pulls", "-f", f"title=À valider : {neuf['titre']}", "-f", f"head={branche}", "-f", "base=main", "-f", f"body={corps}").stdout)["number"]
    for _ in range(4):
        if lance("gh", "api", "-X", "PUT", f"{DEPOT}/pulls/{n}/merge", "-f", "merge_method=squash", ok=False).returncode == 0:
            print(f"EN LIGNE (n° {n}). À écrire dans la réponse :\n<!-- publication:{ident}:{rel} -->"); sys.exit()
        time.sleep(2)
sys.exit("ERREUR : mise en ligne impossible après plusieurs essais.")

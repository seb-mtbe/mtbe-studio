"""Aide commune à deposer.py et analyser.py : appliquer un changement sur la dernière version en ligne, puis fusionner."""
import json, os, subprocess, sys, time
DEPOT = "repos/seb-mtbe/mtbe-studio"
def lance(*a, ok=True):
    r = subprocess.run(a, capture_output=True, text=True)
    if ok and r.returncode: sys.exit(f"ERREUR {' '.join(a[:4])} : {(r.stderr or r.stdout).strip()[-400:]}")
    return r
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
def branche_de_travail():
    b = lance("git", "branch", "--show-current").stdout.strip()
    if not b or b == "main": sys.exit("ERREUR : place-toi sur ta branche de travail, pas sur main.")
    return b
def fusionner(change, titre, msg, corps):
    """change() modifie les fichiers et les ajoute ; rejoué sur la version la plus récente en cas de conflit."""
    branche = branche_de_travail()
    for _ in range(4):
        lance("git", "remote", "prune", "origin")  # la branche est supprimée en ligne après chaque fusion
        lance("git", "fetch", "-q", "origin", "main"); lance("git", "checkout", "-q", "-f", "-B", branche, "origin/main")
        change()
        lance("git", "commit", "-qm", msg); lance("git", "push", "-q", "--force-with-lease", "-u", "origin", branche)
        ouvertes = json.loads(lance("gh", "api", f"{DEPOT}/pulls?state=open&head=seb-mtbe:{branche}").stdout)
        n = ouvertes[0]["number"] if ouvertes else json.loads(lance("gh", "api", f"{DEPOT}/pulls", "-f", f"title={titre}", "-f", f"head={branche}", "-f", "base=main", "-f", f"body={corps}").stdout)["number"]
        for _ in range(4):
            if lance("gh", "api", "-X", "PUT", f"{DEPOT}/pulls/{n}/merge", "-f", "merge_method=squash", ok=False).returncode == 0: return n
            time.sleep(2)
    sys.exit("ERREUR : mise en ligne impossible après plusieurs essais.")

def pointes(d, date):
    """Heures de pointe par réseau pour ce jour-là (le week-end peut avoir les siennes)."""
    from datetime import date as jour
    return {**d.get("pointes", {}), **(d.get("pointes_weekend", {}) if jour.fromisoformat(date).weekday() >= 5 else {})}

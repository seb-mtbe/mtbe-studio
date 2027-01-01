#!/usr/bin/env python3
"""Fabrique un visuel ou une vidéo MTBE et l'ajoute à data.json au statut « à valider ».
Usage (depuis la racine du dépôt) : python3 studio/creation/creer.py demande.json
Mode d'emploi et exemples : studio/creation/MODE-EMPLOI.md
Ne valide et ne publie jamais rien : seul seb le fait, depuis l'appli."""
import json, math, os, re, subprocess, sys
import datetime as dt
from zoneinfo import ZoneInfo
import numpy as np
from commun import pointes
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GRAPHITE, BRONZE, BLANC, GRIS = (17, 20, 22), (216, 173, 112), (244, 244, 244), (170, 178, 184)
POLICES = "/usr/share/fonts/opentype/inter/"
FPS = 30
FORMATS = {"image": (1080, 1350), "story": (1080, 1920), "video": (1080, 1920)}
INTERDITS = r"\b(gratuit\w*|premium|kp0gqk|vx2pqd)\b"

def stop(m): sys.exit("ERREUR : " + m)
def police(t, g="ExtraBold"): return ImageFont.truetype(f"{POLICES}Inter-{g}.otf", int(t))
def douceur(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3

def relief(w, h, graine=7):
    """Courbes de niveau façon carte topographique : la signature « terrain » de MTBE."""
    r = np.random.default_rng(graine); y, x = np.mgrid[0:h, 0:w].astype(np.float32); z = np.zeros((h, w), np.float32)
    for _ in range(9):
        cx, cy, s, a = r.uniform(-.1, 1.1) * w, r.uniform(-.1, 1.1) * h, r.uniform(.16, .42) * w, r.uniform(.5, 1.3) * r.choice([-1, 1])
        z += a * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s))
    n = z * 9; gy, gx = np.gradient(n); d = np.abs(n - np.round(n)) / (np.hypot(gx, gy) + 1e-4)
    trait = np.clip(1.5 - d, 0, 1); maitre = (np.round(n) % 4 == 0)
    return Image.fromarray((trait * np.where(maitre, 82, 40)).astype(np.uint8))

def fond_uni(w, h, graine=7, dx=0, dy=0):
    im = Image.new("RGB", (w + dx, h + dy), GRAPHITE); m = relief(w + dx, h + dy, graine)
    im.paste(Image.new("RGB", m.size, BRONZE), (0, 0), m); return im

def assombrir(im):
    w, h = im.size; g = np.linspace(0, 1, h)[:, None]
    a = np.clip(.42 + .4 * np.abs(g - .45) * 2, 0, .88) * 255
    return Image.composite(Image.new("RGB", (w, h), (8, 9, 10)), im, Image.fromarray(np.repeat(a, w, 1).astype(np.uint8)))

def ouvrir(p):
    p = p if os.path.isabs(p) else os.path.join(RACINE, p)
    if not os.path.exists(p): stop(f"fichier introuvable : {p}")
    return p

def couper(d, texte, f, maxw):
    lignes, cur = [], ""
    for mot in texte.split():
        essai = (cur + " " + mot).strip()
        if cur and d.textlength(essai, font=f) > maxw: lignes.append(cur); cur = mot
        else: cur = essai
    return lignes + [cur] if cur else lignes

def francais(t): return re.sub(r" ([?!:;»…])", "\u00a0\\1", t).replace("« ", "«\u00a0")

def bloc(w, texte, accent, sous, sur, hmax, tmax=132):
    """Texte centré dans une zone sûre : jamais coupé, y compris dans la grille des profils."""
    d = ImageDraw.Draw(Image.new("RGB", (9, 9))); maxw = w - 220; texte, accent, sous = map(francais, (texte, accent, sous))
    for t in range(tmax, 43, -4):
        f, fs = police(t), police(max(36, min(50, t * .42)), "Medium")
        ls = [(l, f, BLANC, 1.1) for l in couper(d, texte, f, maxw)] + [(l, f, BRONZE, 1.1) for l in couper(d, accent, f, maxw)]
        if sous: ls += [("", fs, BLANC, .7)] + [(l, fs, (222, 225, 227), 1.35) for l in couper(d, sous, fs, maxw)]
        if sur: ls = [(sur.upper(), police(34, "Bold"), BRONZE, 2.1)] + ls
        h = sum(q.size * k for _, q, _, k in ls)
        if t > 84 and any(len(l) <= 3 for l, q, _, _ in ls if q is f): continue  # pas de petit mot seul sur sa ligne
        if h <= hmax and all(d.textlength(l, font=q) <= maxw for l, q, _, _ in ls): break
    else: stop("texte trop long pour le visuel : raccourcis-le.")
    im = Image.new("RGBA", (w, int(h) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 10
    for l, q, c, k in ls:
        d.text((w / 2, y), l, font=q, fill=c + (255,), anchor="ma"); y += q.size * k
    ombre = Image.new("RGBA", im.size, (0, 0, 0, 0)); ombre.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.1))))
    return Image.alpha_composite(ombre, im)

def coller(cv, lay, x, y, a=1.0):
    if a <= 0: return
    if a < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    cv.paste(lay, (int(x), int(y)), lay)

def marque(cv, haut, bas=None):
    w, h = cv.size; d = ImageDraw.Draw(cv); f = police(40); a, b = "MTB ", "EXPLORER"
    x = (w - d.textlength(a + b, font=f)) / 2
    d.text((x, haut), a, font=f, fill=BLANC); d.text((x + d.textlength(a, font=f), haut), b, font=f, fill=BRONZE)
    if bas is not None:
        d.line([(w / 2 - 45, bas - 34), (w / 2 + 45, bas - 34)], fill=BRONZE, width=4)
        d.text((w / 2, bas), "Maîtrise ton terrain.", font=police(38, "SemiBold"), fill=BLANC, anchor="ma")

def cadre(src, w, h):
    im = ImageOps.fit(src.convert("RGB"), (w, h), Image.LANCZOS, centering=(.5, 0)); m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=255)
    out = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); ImageDraw.Draw(out).rounded_rectangle([0, 0, w + 15, h + 15], 48, fill=(12, 13, 14, 255), outline=BRONZE + (255,), width=4)
    out.paste(im, (8, 8), m); return out

def mention(cv, y):
    ImageDraw.Draw(cv).text((cv.width / 2, y), "Visuel généré par IA", font=police(26, "Medium"), fill=GRIS, anchor="ma")

def image(q, sortie, fmt):
    w, h = FORMATS[fmt]
    cv = assombrir(ImageOps.fit(ImageOps.exif_transpose(Image.open(ouvrir(q["fond"]))).convert("RGB"), (w, h), Image.LANCZOS)) if q.get("fond") else fond_uni(w, h, q.get("graine", 7))
    haut, bas = (250, h - 400) if fmt == "story" else (96, h - 140)
    marque(cv, haut, bas); z0, z1 = haut + 110, bas - 70
    b = bloc(w, q.get("texte", ""), q.get("accent", ""), q.get("sous", ""), q.get("surtitre", ""), z1 - z0)
    coller(cv, b, 0, z0 + (z1 - z0 - b.height) / 2)
    if q.get("ia"): mention(cv, bas + 60)
    cv.save(sortie, quality=93, subsampling=0)

def video(q, sortie):
    w, h = FORMATS["video"]; scenes = q.get("scenes") or stop("une vidéo a besoin de « scenes ».")
    for s in scenes: s["duree"] = float(s.get("duree", 3))
    fin = 3.0 if q.get("fin", True) else 0.0; tot = sum(s["duree"] for s in scenes); total = tot + fin
    if not 3 <= total <= 60: stop(f"durée {total:.0f} s : reste entre 3 et 60 s.")
    lect = src = None
    if q.get("video_fond"):
        src = ouvrir(q["video_fond"])
        lect = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", str(q.get("debut", 0)), "-i", src, "-t", str(tot + .5), "-an",
            "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    grand = fond_uni(w, h, q.get("graine", 7), 60, 160)
    if q.get("fond"): grand = assombrir(ImageOps.fit(ImageOps.exif_transpose(Image.open(ouvrir(q["fond"]))).convert("RGB"), grand.size, Image.LANCZOS))
    prep = []
    for s in scenes:
        cap = cadre(Image.open(ouvrir(s["capture"])), 620, 1080) if s.get("capture") else None
        prep.append((bloc(w, s.get("texte", ""), s.get("accent", ""), s.get("sous", ""), s.get("surtitre", ""), 400 if cap else 1000, 84 if cap else 132), cap))
    logo = Image.open(os.path.join(RACINE, "studio/montage/logo-mtbe.png")).convert("RGB").resize((360, 360), Image.LANCZOS)
    lm = Image.new("L", (360, 360), 0); ImageDraw.Draw(lm).rounded_rectangle([0, 0, 359, 359], 70, fill=255); logo.putalpha(lm)
    f1 = bloc(w, "Maîtrise", "ton terrain.", "Bêta ouverte : 50 testeurs Android et 50 testeurs iPhone", "", 520, 104)
    f2 = bloc(w, "", "tally.so/r/yXDGL0", "Instagram : @mtbexplorer.fr", "", 260, 60)
    ombre = Image.fromarray((np.clip(.30 + .35 * np.abs(np.linspace(0, 1, h) - .5) * 2, 0, .8)[:, None] * 255 * np.ones((1, w))).astype(np.uint8)); noir = Image.new("RGB", (w, h), (8, 9, 10))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-"]
        + (["-ss", str(q.get("debut", 0)), "-i", src] if src and q.get("son") else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"])
        + ["-map", "0:v", "-map", "1:a?", "-map_metadata", "-1", "-af", f"apad,afade=t=out:st={max(0, total - 1)}:d=1", "-t", str(total), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", sortie], stdin=subprocess.PIPE)
    dern = None
    for n in range(round(total * FPS)):
        t = n / FPS; k = t / total; x0, y0 = int(60 * k), int(160 * k); cv = None
        if lect and t < tot:
            brut = lect.stdout.read(w * h * 3)
            if len(brut) == w * h * 3: dern = Image.frombytes("RGB", (w, h), brut)
            if dern is None: stop("vidéo de fond illisible.")
            cv = Image.composite(noir, dern, ombre)
        if cv is None: cv = grand.crop((x0, y0, x0 + w, y0 + h))
        if t < tot:
            marque(cv, 200); d0 = 0
            for i, (s, (b, cap)) in enumerate(zip(scenes, prep)):
                if t < d0 + s["duree"]: break
                d0 += s["duree"]
            lt, reste = t - d0, d0 + s["duree"] - t
            # la première image est complète dès le départ : c'est elle qui sert de couverture et d'accroche
            a = (1 if i == 0 else douceur(lt / .35)) * douceur(reste / .2); g = (1 - a) * 40 if lt < reste else 0
            if cap: coller(cv, b, 0, 270 + g, a); coller(cv, cap, (w - cap.width) / 2, 700 + g * 2, a)
            else: coller(cv, b, 0, (h - b.height) / 2 + g, a)
            if q.get("ia"): mention(cv, h - 380)
        else:
            a = douceur((t - tot) / .5); coller(cv, logo, (w - 360) / 2, 330, a); coller(cv, f1, 0, 740, a); coller(cv, f2, 0, 1330, douceur((t - tot - .4) / .5))
        enc.stdin.write(cv.tobytes())
    enc.stdin.close()
    if enc.wait(): stop("encodage vidéo raté.")
    if lect: lect.kill()

def main():
    if len(sys.argv) != 2: stop("usage : creer.py demande.json")
    q = json.load(open(sys.argv[1], encoding="utf-8")); fmt = q.get("format")
    if fmt not in FORMATS: stop("« format » doit être image, story ou video.")
    leg = q.get("legendes") or {}
    if fmt == "story": leg = {"instagram": ""}
    if not leg or set(leg) - {"instagram", "facebook", "tiktok"}: stop("« legendes » : instagram, facebook et/ou tiktok.")
    if fmt == "image": leg.pop("tiktok", None)
    if len(leg.get("instagram", "")) > 2200: stop("légende Instagram trop longue (2 200 caractères maximum).")
    vu = re.search(INTERDITS, json.dumps(q, ensure_ascii=False), re.I)
    if vu: stop(f"mot interdit par la charte : {vu.group(0)}")
    if q.get("ia") and fmt != "story" and not all(re.search(r"\bIA\b", x) for x in leg.values()): stop("visuel IA : écris « Visuel généré par IA » dans chaque légende.")
    if not q.get("titre"): stop("« titre » manquant.")
    quand = dt.datetime.fromisoformat(f"{q['date']}T{q['heure']}").replace(tzinfo=ZoneInfo("Europe/Paris"))
    if not re.fullmatch(r"\d\d:\d\d", q["heure"]) or quand < dt.datetime.now(ZoneInfo("Europe/Paris")) - dt.timedelta(minutes=5): stop("date ou heure passée ou mal écrite (AAAA-MM-JJ, HH:MM, heure de Paris).")
    chemin = os.path.join(RACINE, "data.json"); d = json.load(open(chemin, encoding="utf-8"))
    heures = {} if fmt == "story" or q.get("heure_unique") else {n: h for n, h in {**pointes(d, q["date"]), **q.get("heures", {})}.items() if n in leg}
    v = next((x for x in d["videos"] if x["id"] == q.get("id")), None)
    if q.get("id") and not v: stop(f"{q['id']} introuvable.")
    if v and (v["statut"] == "publié" or v.get("publie")): stop("déjà publié : crée une nouvelle publication.")
    ident = v["id"] if v else "v%d" % (1 + max([int(x["id"][1:]) for x in d["videos"] if re.fullmatch(r"v\d+", x["id"])] + [d.get("dernier", 0)]))
    n = (v.get("version", 1) + 1) if v else 1
    cle, ext, dos = ("video", "mp4", "videos") if fmt == "video" else ("image", "jpg", "visuels")
    rel = f"{dos}/{ident}-{n}.{ext}"; os.makedirs(os.path.join(RACINE, dos), exist_ok=True); sortie = os.path.join(RACINE, rel)
    video(q, sortie) if fmt == "video" else image(q, sortie, fmt)
    neuf = {"id": ident, "titre": q["titre"], "date": q["date"], "heure": q["heure"], **({"heures": heures} if heures else {}), cle: rel, "format": fmt, "version": n, "legendes": leg, "statut": "à valider", "note": ""}
    if v: v.clear(); v.update(neuf)
    else: d["videos"].append(neuf)
    d["dernier"] = max(d.get("dernier", 0), int(ident[1:]) if ident[1:].isdigit() else 0)
    json.dump(d, open(chemin, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if fmt == "video":  # planche de contrôle, à regarder avant de déposer
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sortie, "-vf", "fps=1,scale=270:-1,tile=6x3", "-frames:v", "1", "/tmp/controle.jpg"], check=True)
    else: Image.open(sortie).resize((540, 675 if fmt == "image" else 960)).save("/tmp/controle.jpg")
    print(f"ID {ident}\nFICHIER {rel}\nMARQUEUR <!-- publication:{ident}:{rel} -->\nCONTROLE /tmp/controle.jpg")

main()

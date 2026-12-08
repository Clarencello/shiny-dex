"""Download a shiny sprite for every form, shrink to 96px WebP, report which source was used."""
import json, sys, io, os, urllib.request, concurrent.futures as cf
from PIL import Image

forms = json.load(open(sys.argv[1]))
outdir = sys.argv[2]
os.makedirs(outdir, exist_ok=True)
R = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon"


def candidates(f):
    suffix = f["key"][len(f["key"].split("-")[0]):] if False else None
    form_part = f["key"].split("-", 1)[1] if "-" in f["key"] else ""
    # species identifier may itself contain '-' (e.g. mr-mime); use form suffix from key when possible
    c = [f"{R}/other/home/shiny/{f['pid']}.png"]
    if f["pid"] < 10000 and not f["default"]:
        c = []
    if form_part:
        # try last-segment style names used by the sprites repo, e.g. 201-b, 666-polar, 869-...
        parts = f["key"].split("-")
        for i in range(1, len(parts)):
            c.append(f"{R}/other/home/shiny/{f['dex']}-{'-'.join(parts[i:])}.png")
    c.append(f"{R}/other/home/shiny/{f['pid']}.png")
    c.append(f"{R}/shiny/{f['pid']}.png")
    if form_part:
        parts = f["key"].split("-")
        for i in range(1, len(parts)):
            c.append(f"{R}/shiny/{f['dex']}-{'-'.join(parts[i:])}.png")
    c.append(f"{R}/other/home/{f['pid']}.png")
    seen, res = set(), []
    for u in c:
        if u not in seen:
            seen.add(u); res.append(u)
    return res


def get(u):
    try:
        with urllib.request.urlopen(u, timeout=30) as r:
            return r.read()
    except Exception:
        return None


def work(f):
    dst = f"{outdir}/{f['key']}.webp"
    if os.path.exists(dst):
        return f["key"], "cached"
    for u in candidates(f):
        b = get(u)
        if b:
            im = Image.open(io.BytesIO(b)).convert("RGBA")
            bbox = im.getbbox()
            if bbox:
                im = im.crop(bbox)
            im.thumbnail((96, 96), Image.LANCZOS)
            canvas = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
            canvas.paste(im, ((96 - im.width) // 2, (96 - im.height) // 2))
            canvas.save(dst, "WEBP", quality=80, method=6)
            return f["key"], u.replace(R, "")
    return f["key"], None


with cf.ThreadPoolExecutor(24) as ex:
    results = list(ex.map(work, forms))
src = dict(results)
json.dump(src, open(f"{outdir}/../sprite_sources.json", "w"), indent=0)
missing = [k for k, v in src.items() if v is None]
nonshiny = [k for k, v in src.items() if v and "/shiny/" not in v]
nonhome = [k for k, v in src.items() if v and "/home/" not in v]
print("missing", len(missing), missing)
print("non-shiny fallback", len(nonshiny), nonshiny)
print("small (non-HOME) shiny", len(nonhome))

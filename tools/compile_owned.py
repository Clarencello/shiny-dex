"""Turn tools/observations.txt into owned.json, validating every token against forms.json.

Usage: python3 tools/compile_owned.py   (run from the repo root)
"""
import json, re, sys

data = json.load(open("forms.json"))
forms = data["forms"]
ident = {int(k): v[0] for k, v in data["species"].items()}
keys = {f["k"] for f in forms}
default_key = {}
for f in forms:
    default_key.setdefault(f["d"], f["k"])  # forms.json lists the default form first

through, owned, unsure, errors = 0, [], [], []
for line in open("tools/observations.txt"):
    line = line.split("#", 1)[0].strip()
    if not line:
        continue
    if line.startswith("through:"):
        through = int(line.split(":")[1]); continue
    for tok in line.split():
        q = tok.endswith("?")
        tok = tok.rstrip("?")
        m = re.fullmatch(r"(\d+)(?:\+(.+))?", tok)
        if not m:
            errors.append(f"bad token {tok}"); continue
        dex, suf = int(m.group(1)), m.group(2)
        base = default_key[dex]
        if suf:
            key = f"{ident[dex]}-{suf}"
            key = key if key in keys else None
        else:
            key = base
        if not key:
            errors.append(f"unknown form {tok}"); continue
        if key in owned:
            errors.append(f"duplicate {tok}")
        owned.append(key)
        if q:
            unsure.append(key)

if errors:
    sys.exit("\n".join(errors))
json.dump({"through": through, "owned": owned, "unsure": unsure},
          open("owned.json", "w"), separators=(",", ":"))
print(f"through #{through}: {len(owned)} owned, {len(unsure)} unsure")

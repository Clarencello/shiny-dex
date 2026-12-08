"""Build the candidate Pokémon HOME National Pokédex form list from PokeAPI CSVs.

Rules are a best guess of HOME's form list; every exclusion is tagged so it can be
toggled once screenshots/total count (1496) confirm or refute it.
"""
import csv, json, sys, collections

D = sys.argv[1]  # data dir
OUT = sys.argv[2]

forms = list(csv.DictReader(open(f"{D}/pokemon_forms.csv")))
pokemon = {r["id"]: r for r in csv.DictReader(open(f"{D}/pokemon.csv"))}
sp_names = {}
for r in csv.DictReader(open(f"{D}/pokemon_species_names.csv")):
    if r["local_language_id"] == "9":
        sp_names[int(r["pokemon_species_id"])] = r["name"]
form_names = {}
for r in csv.DictReader(open(f"{D}/pokemon_form_names.csv")):
    if r["local_language_id"] == "9":
        form_names[r["pokemon_form_id"]] = (r["form_name"], r["pokemon_name"])


def category(f, sp):
    fi = f["form_identifier"]
    if "totem" in fi:
        return "totem"
    if sp == 25 and fi in ("rock-star", "belle", "pop-star", "phd", "libre", "cosplay", "starter"):
        return "cosplay_starter"
    if sp == 133 and fi == "starter":
        return "cosplay_starter"
    if fi == "primal":
        return "primal"
    if f["is_mega"] == "1":
        return "mega"
    if "gmax" in fi:
        return "gmax"
    if sp == 890 and fi == "eternamax":
        return "eternamax"
    if f["is_battle_only"] == "1":
        return "battle_only"
    if sp == 774 and "meteor" in fi:
        return "minior_meteor"
    if sp == 493 and fi == "unknown":
        return "arceus_unknown"
    if sp in (1007, 1008) and f["is_default"] == "0":
        return "ride_mode"
    if sp == 718 and "power-construct" in fi:
        return "zygarde_pc"
    if sp == 744 and fi == "own-tempo":
        return "own_tempo"
    if sp == 172 and fi == "spiky-eared":
        return "spiky_pichu"
    if sp in (664, 665) and f["is_default"] == "0":
        return "scatterbug_pattern"
    if sp in (592, 593, 668) and fi == "female":
        return "gender_diff_female"
    return "normal"


# Categories included in the HOME list (calibrated against the 1496 total).
INCLUDE = {"normal", "mega", "gmax", "primal", "battle_only", "eternamax"}
EXCLUDE_IDS = {"zacian-crowned", "zamazenta-crowned",
               # HOME shows one entry each (user-confirmed 2026-12-08)
               "mothim-sandy", "mothim-trash", "sinistea-antique", "polteageist-antique"}
PLAIN_NAME = {"mothim-plant", "sinistea-phony", "polteageist-phony"}  # held-item forms, revert in HOME

out = []
for f in forms:
    p = pokemon[f["pokemon_id"]]
    sp = int(p["species_id"])
    cat = category(f, sp)
    # HOME shows Minior's Meteor Form as a single entry (confirmed by screenshot).
    if f["identifier"] == "minior-red-meteor":
        cat = "minior_meteor_single"
    elif cat not in INCLUDE or f["identifier"] in EXCLUDE_IDS:
        continue
    fname, pname = form_names.get(f["id"], ("", ""))
    species = sp_names[sp]
    label = pname or (f"{species} ({fname})" if fname else species)
    if f["identifier"] in PLAIN_NAME:
        label = species
    if cat == "minior_meteor_single":
        fname, label = "Meteor Form", "Meteor Form Minior"
    out.append({
        "key": "minior-meteor" if cat == "minior_meteor_single" else f["identifier"],
        "dex": sp,
        "species": species,
        "form": fname,
        "name": label,
        "cat": cat,
        "pid": int(f["pokemon_id"]),
        "fid": int(f["id"]),
        "order": int(f["order"]),
        "default": f["is_default"] == "1" and p["is_default"] == "1",
    })

# HOME ordering: by dex, then default first, then PokeAPI form order.
out.sort(key=lambda x: (x["dex"], not x["default"], x["order"], x["fid"]))
print("total", len(out), collections.Counter(x["cat"] for x in out))
json.dump(out, open(OUT, "w"), indent=0, ensure_ascii=False)
sp_ident = {int(r["id"]): r["identifier"] for r in csv.DictReader(open(f"{D}/pokemon_species.csv"))}
species = {}
for x in out:
    species.setdefault(x["dex"], [sp_ident[x["dex"]], x["species"]])
repo = {"total": len(out),
        "species": {str(k): v for k, v in species.items()},
        "forms": [{"k": x["key"], "d": x["dex"], "n": x["name"]} for x in out]}
json.dump(repo, open(sys.argv[3], "w"), separators=(",", ":"), ensure_ascii=False)

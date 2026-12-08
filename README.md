# Shiny Dex

Pokémon HOME shiny National Pokédex tracker (1496 forms), built for quick checks on an iPhone.

- Site: https://clarencello.github.io/shiny-dex/
- Progress is stored on each phone (localStorage). Move it between phones with **⋯ → Share sync link**.
- `forms.json` — form list (generated from PokeAPI data by `tools/build/`), `owned.json` — data transcribed from HOME screenshots (`tools/observations.txt` → `python3 tools/compile_owned.py`).
- Sprites: PokeAPI sprites repo (HOME renders), resized to 96px WebP.

# Shiny Dex

Pokémon HOME shiny National Pokédex tracker (1496 forms), built for quick checks on an iPhone.

- Site: https://clarencello.github.io/shiny-dex/
- Progress is stored on each phone (localStorage). Move it between phones with **⋯ → Share sync link**.
- `forms.json` — form list (generated from PokeAPI data by `tools/build/`), `owned.json` — data transcribed from HOME screenshots (`tools/observations.txt` → `python3 tools/compile_owned.py`).
- Sprites: PokeAPI sprites repo (HOME renders), resized to 96px WebP.
- Extra dexes, each stored apart from the shiny data; the 🗂 button shows/hides them all, the ⋯ menu switches each one. The sync link carries everything.
  - GO: shiny living dex of Pokémon that came from GO, with how many of each form are held. `go.json`: `owned` (form key -> count), `exclude` (forms that cannot sit in a HOME box or do not exist in GO; shiny-locked forms from `locked.json` are left out as well), `released` (species with shiny out in GO, approximate, dated by `asOf`), `notOut` (forms of those species without a shiny in GO).
  - FRLG: HOME "Kanto Pokédex (GBA)", `frlg.json` + `sprites/frlg/`.
  - Z-A: HOME Hyperspace Pokédex, `za.json` (`list` = National Dex numbers in dex order) + `sprites/za/`.
  - `through` in `go.json` / `za.json` = how far the screenshots reach. Raising it adds only the newly covered range on phones that already have data.

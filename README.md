# comrade-icons

My Android icon pack: [Arcticons](https://github.com/Arcticons-Team/Arcticons) (teal line icons) with a red
"main suite" for the apps I build, plus traced icons for apps Arcticons doesn't cover. One pack, so the launcher
needs no per-app overrides (`scope.md` has the decisions).

- `build.py` — builds the pack from an Arcticons source checkout in `../arcticons-src`.
- `mapping.txt` — hand-picked Arcticons substitutes; `red.txt` — the red main suite; `keep.txt` — apps whose own
  icon stays (no entry in the pack); `sources.txt` — where each traced icon comes from.
- `make_svgs.py` — traces an app's monochrome layer into a 48x48 line SVG in Arcticons' style (`generated/`).
  It reads masks from a local `cache/` taken from the launcher's icon cache; that folder holds other apps'
  original icons and is not included.

Credits & licence: built on **Arcticons** by the Arcticons Team (icons CC BY-SA 4.0, code GPL-3.0). The icons
here, including `generated/`, are **CC BY-SA 4.0**; app names and logos belong to their owners. The scripts are
GPL-3.0-or-later (`LICENSE`). Proof of concept, not maintained.

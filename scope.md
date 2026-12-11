# comrade-icons -- scope (append-only: new dated entries, never edit old ones)

## 2026-10-28 -- origin and decisions (user + Claude, chat)

**Problem (user):** the home screen used to mix two icon packs: the GREEN (teal) Arcticons pack for
everything, with the RED version hand-picked for the "main suite". Lawnchair made that mix awkward to
keep (per-app overrides; only one -- Diana -> moonlight teal -- survived, checked 10-28), so the user
runs one pack now. Wanted: ONE icon pack that already IS that mix, so nothing has to be fought for in
the launcher -- and the same pack drives the AuraOrbit Lite app ball (its IconPackManager already
reads ADW packs: appfilter.xml), which then only needs a hologram/flicker treatment (separate scope).

**Decided (user):**
- Base = Arcticons (the installed com.donnnno.arcticons.daynight.teal / .red are 14.9.1; their build
  tree is not on comrade any more). Every icon green; RED for the main suite.
- Main suite = all apps we built + all system apps we added to the ROM (APPS_MANIFEST "ship yes",
  e.g. MiXplorer, Immich) + YouTube, YouTube Music, Claude, Gemini, Shizuku, OwnDroid, Dhizuku.
  ("that should be it")
**Open:** which green -- the teal pack's colour or the UI green (#00FFA3 -> #00FFB2, clock chip);
red = the UI's #FC0060 (dock icons) unless the user says otherwise.

**Plan (Claude):** build our own pack APK from the Arcticons source (one app, own package): one
colour for all, the red list as a plain text file (package names), plus a mapping file for our forks
that Arcticons doesn't know (fork package -> the upstream app's icon, e.g. Diana -> moonlight).
Changing the list = one rebuild. Built on comrade, installed as a normal app.

## 2026-10-28 -- colours, uncovered apps, generated icons (user + Claude)

**Colours (user: "the teal app colour is good, we hand picked that"):** green = the old teal pack's
icon_color #66FFE8, red = the old red pack's #FF0062 (= what the dock icons render), read from their
resources.arsc.
**Uncovered apps (user: "check for not covered apps and replace them"; "not home screen in
general"):** every launcher app (167) checked against Arcticons' appfilter: 116 exact, 1 package-only,
50 uncovered. User: "isn't there a tool that takes the shape and makes a unicolour icon?" -> yes:
each app's own shape, in this order:
1. our own apps that already have hand-drawn one-colour line icons (Cybersyn, Plenum, SpectreBoard,
   JDSP, mpv, Com-Broadcast, UDTTSR, Captions): their own icon, traced;
2. apps with a real themed (monochrome) layer: that layer, traced (potrace);
3. forks whose original has an Arcticons icon: that one (VLC, Moonlight for Diana, Dolphin, Immich,
   OpenCamera, ShaderEditor, HeliBoard, Tasker...);
4. the rest (Lawnchair's auto-"monochrome" is just the tinted colour icon): the hand-picked
   Arcticons substitute in mapping.txt.
Masks come from Lawnchair's own icon cache (app_icons.db: icon + mono_icon = raw A8 156x156), not
from pulling APKs. Thin shapes stay filled (they already read as line art), solid blobs are traced
as OUTLINES so they match Arcticons' line style. Generated SVGs: 48x48 viewBox, white, like
Arcticons' icons/white/, fed through Arcticons' own SVG -> vector step.

## 2026-10-28 -- our own icons stay (user)

User: "that unfortunately also overrides our own icons we made ourselves". The 8 apps with our
hand-drawn red line icons (Com-Broadcast, Cybersyn, JDSP, mpv, Plenum, SpectreBoard, UDTTSR,
Captions) were TRACED into the pack, which replaced the originals with a lesser copy. Now they are
in `keep.txt`: the pack has no entry for them at all, so the launcher shows the app's own icon.
- 10-28 user: "and termux" -> com.termux added to keep.txt (its own icon stays).

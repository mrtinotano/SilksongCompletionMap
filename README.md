<!-- Written by tools/readme.py: edit there, not here. -->
<p align="center">
  <img src="web/icon.svg" width="96" height="96" alt="Silksong 107% In-Game Map">
</p>

<h1 align="center">Silksong 107% In-Game Map</h1>

<p align="center">
  <b>Hollow Knight: Silksong interactive map, 100% completion guide and in-game mod.</b><br>
  Every collectible on the game's own map, with the game's own icons and how to get each one, in the game's 11 languages.
</p>

<p align="center">
  <a href="https://mrtinotano.github.io/SilksongCompletionMap/web/"><img src="https://img.shields.io/badge/web-map-c9a46b?style=flat-square" alt="Interactive map"></a>
  <a href="https://github.com/mrtinotano/SilksongCompletionMap/releases/latest"><img src="https://img.shields.io/github/v/release/mrtinotano/SilksongCompletionMap?style=flat-square&label=mod&color=c9a46b" alt="mod"></a>
  <a href="https://github.com/mrtinotano/SilksongCompletionMap/releases"><img src="https://img.shields.io/github/downloads/mrtinotano/SilksongCompletionMap/total?style=flat-square&color=4a4a4a" alt="downloads"></a>
  <img src="https://img.shields.io/badge/languages-11-4a4a4a?style=flat-square" alt="11">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/mrtinotano/SilksongCompletionMap?style=flat-square&color=4a4a4a" alt="MIT"></a>
  <a href="https://ko-fi.com/adriamartin"><img src="https://img.shields.io/badge/Ko--fi-support-FF5E5B?style=flat-square&logo=ko-fi&logoColor=white" alt="Ko-fi"></a>
</p>

<p align="center">
  <b>English</b> ·
  <a href="readme/README.es.md">Español</a> ·
  <a href="readme/README.fr.md">Français</a> ·
  <a href="readme/README.de.md">Deutsch</a> ·
  <a href="readme/README.it.md">Italiano</a> ·
  <a href="readme/README.pt.md">Português (Brasil)</a> ·
  <a href="readme/README.ru.md">Русский</a> ·
  <a href="readme/README.ja.md">日本語</a> ·
  <a href="readme/README.ko.md">한국어</a> ·
  <a href="readme/README.zh.md">简体中文</a> ·
  <a href="readme/README.zh-TW.md">繁體中文</a>
</p>

<p align="center">
  <a href="https://mrtinotano.github.io/SilksongCompletionMap/web/?lang=en"><b>Interactive map</b></a> ·
  <a href="https://github.com/mrtinotano/SilksongCompletionMap/releases/latest"><b>Download the mod</b></a> ·
  <a href="https://github.com/mrtinotano/SilksongCompletionMap/issues/new/choose">Report a wrong item</a> ·
  <a href="https://ko-fi.com/adriamartin">Donate</a>
</p>

<p align="center">
  <a href="https://mrtinotano.github.io/SilksongCompletionMap/web/?lang=en"><img src="web/img/og.png" width="860" alt="Silksong 107% Map — Interactive Collectibles Guide"></a>
</p>

## Highlights
- **Every collectible for 100%:** Mask Shards, Spool Fragments, Lost fleas, Tools, Crests, Abilities, Silk Hearts, Lockets, Relics, Mementos, Maps, Craftmetal, Pale Oil, Keys.
- **The game's own map and icons:** each room drawn as in the game, each item with its in-game icon. Positions are read from the game files, not copied from wikis.
- **How to get each one:** boss, arena or cage, required abilities, Act 3 only items and other conditions; and a Shops tab with what each vendor sells and the price.
- **Every wish (side quest)** in a Wishes tab: who gives it, act and requirements, where to find what it asks for, and the reward.
- **Fishing (Sea of Sorrow):** every spot where the Linecaster catches reelbugs, with the chance of each one and the lure it needs. In the mod they show once you have the Linecaster and hide once you have caught everything there.
- **In the game's 11 languages**, with the official names of items, areas and characters.
- **Progress saved** in your browser, with export and import. Installable as an app; works offline.
- **In-game mod (BepInEx 5):** the same icons on Silksong's own map, collected items hidden on their own from your save, and **F9** lists what is still missing in your area.

Fan-made, not affiliated with or endorsed by Team Cherry. The map art, icons and game texts are (c) Team Cherry; see [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

## Web map
- Open it at [https://mrtinotano.github.io/SilksongCompletionMap/web/](https://mrtinotano.github.io/SilksongCompletionMap/web/) and pick your language at the top left.
- Wheel to zoom, drag to move, click an icon for details, double-click to tick it off.
- Extras hidden by default: benches, rosaries, shell shards and others.

## In-game mod
1. Install [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) in the game folder and start the game once.
2. Download `Silksong100Map.zip` from [Releases](https://github.com/mrtinotano/SilksongCompletionMap/releases/latest) and unzip it into `BepInEx/plugins/Silksong100Map/`.
3. Open the map in the inventory.

What you already have hides on its own: the mod reads your save (room flags, fleas, abilities, maps, tools, crests, relics and mementos). The F9 panel follows the game's language.

- **F6**: show or hide all of the mod's markers.
- **F7**: also show the extras you don't need for 100%: benches, rosary caches, shell shards, Bellway stations, Shakra (the map seller) and quest items. Press again to hide them.
- **F8**: write a diagnostic to `Player.log` with the markers currently visible. Only useful when reporting a bug.
- **F9**: open a panel with what you still lack in the area you are in and how to get each item. Press again to close it. Below it, the wishes you have in progress, with a tip and their reward; the items they ask for also show on the map while they are in progress.
- **F10**: also show what you lack in rooms you have not discovered yet (normally an item appears once its room is on your map). What you already have never shows. It turns off every time you start the game.
- **F11**: show only what counts for the game's completion % (107% with Sea of Sorrow) or is needed to get it (fleas, craftmetal, keys...). Without it, the F9 panel tags the rest. A dotted line on the map leads you to the nearest of those you can already get. Press F11 again for the next target; after the last one it turns off.

<p align="center">
  <img src="web/img/mod/map.jpg" width="49%" alt="F6"> <img src="web/img/mod/panel.jpg" width="49%" alt="F9">
  <img src="web/img/mod/shops.jpg" width="49%" alt="F9"> <img src="web/img/mod/wishes.jpg" width="49%" alt="F9">
</p>

## Known limitations
- Items given by quests, bosses or dialogue with no object in the room are not on the map (purchases are, in the Shops tab).
- How to get each item is summarized from [hollowknight.wiki](https://hollowknight.wiki); the extra hints (room boss, arena, cage, conditions) come from the game's data.
- Rooms the game's map does not draw show as a dashed outline of estimated size.
- Benches, rosary caches and Shakra cannot be detected as collected: with F7 on, they always show.
- Texts not taken from the game (interface, hints and conditions) are our own translations.

## Feedback
An item in the wrong place, a missing one, or an idea? [Open an issue](https://github.com/mrtinotano/SilksongCompletionMap/issues/new/choose) (there is a form for each).

## For developers
Everything comes from the installed game: the scripts in `tools/` (Python, UnityPy) regenerate the data, so new items and areas from patches or DLC can be added by running them again.

| Folder | Contents |
|---|---|
| `web/` | The interactive map (HTML and JS, no dependencies), installable as an app. |
| `web/data/` | `items.json` (750 places), `rooms.json`, `map.json`, `shops.json` and `i18n/` (11 languages). |
| `web/img/` | `map.webp` (the game's map) and `icons/`. |
| `mod/` | The BepInEx 5 plugin: `powershell -File mod/build.ps1` builds it with .NET Framework's `csc.exe` (no SDK needed). |
| `tools/` | The scripts that read the game files; `readme.py` writes these READMEs. |

Run the web locally: `python -m http.server` at the repo root, then open `http://localhost:8000/web/`.

Regenerate the data:
```powershell
pip install UnityPy TypeTreeGeneratorAPI Pillow cryptography
cd tools
python index_assets.py; python extract.py; python mapx.py; python lockscan.py; python fishing.py; python transitions.py; python special_links.py
python build_data.py .; python shops.py .; python quests.py .
python mapimg.py; python icons.py; python i18n.py .; python ogimage.py; python readme.py
```

## Support
The map and the mod are free and have no ads. If they helped you reach 100% and you want to thank the work, you can [buy me a coffee on Ko-fi](https://ko-fi.com/adriamartin). Thank you!

<a href="https://ko-fi.com/adriamartin"><img src="https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Ko-fi"></a>

<sub>Keywords: Silksong map, Silksong 100%, Silksong guide, Silksong interactive map, Silksong collectibles, mask shards, spool fragments, lost fleas, crests, tools, relics, Silksong DLC, Silksong mod.</sub>

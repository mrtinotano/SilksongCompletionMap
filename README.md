<p align="center">
  <img src="web/icon.svg" width="96" height="96" alt="Silksong 100% Map logo">
</p>

<h1 align="center">Silksong 100% Map</h1>

<p align="center">
  <b>Hollow Knight: Silksong interactive map, 100% completion guide and in-game mod.</b><br>
  Every collectible on the game's own map, with the game's own icons, how to get each one, in the game's 11 languages.
</p>

<p align="center">
  <a href="https://mrtinotano.github.io/SilksongCompletionMap/web/"><img src="https://img.shields.io/badge/open-the%20map-c9a46b?style=flat-square" alt="Open the map"></a>
  <a href="https://github.com/mrtinotano/SilksongCompletionMap/releases/latest"><img src="https://img.shields.io/github/v/release/mrtinotano/SilksongCompletionMap?style=flat-square&label=mod&color=c9a46b" alt="Latest mod version"></a>
  <a href="https://github.com/mrtinotano/SilksongCompletionMap/releases"><img src="https://img.shields.io/github/downloads/mrtinotano/SilksongCompletionMap/total?style=flat-square&color=4a4a4a" alt="Downloads"></a>
  <img src="https://img.shields.io/badge/languages-11-4a4a4a?style=flat-square" alt="Eleven languages">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/mrtinotano/SilksongCompletionMap?style=flat-square&color=4a4a4a" alt="MIT license"></a>
  <a href="https://ko-fi.com/adriamartin"><img src="https://img.shields.io/badge/Ko--fi-support%20the%20project-FF5E5B?style=flat-square&logo=ko-fi&logoColor=white" alt="Support on Ko-fi"></a>
</p>

<p align="center">
  <a href="https://mrtinotano.github.io/SilksongCompletionMap/web/"><b>Interactive map</b></a> ·
  <a href="https://github.com/mrtinotano/SilksongCompletionMap/releases/latest"><b>Download the mod</b></a> ·
  <a href="https://github.com/mrtinotano/SilksongCompletionMap/issues/new/choose">Report a wrong item</a> ·
  <a href="https://ko-fi.com/adriamartin">Donate</a> ·
  <a href="#español">Español</a>
</p>

<p align="center">
  <a href="https://mrtinotano.github.io/SilksongCompletionMap/web/"><img src="web/img/og.png" width="860" alt="Silksong 100% Map: the game's map with every collectible"></a>
</p>

## Highlights

- **Interactive map / checklist (web + installable app):** zoom and pan the full Silksong world map, filter by category, search, tick items off; progress is saved in your browser and can be exported. Works offline after the first visit.
- **Exact locations:** every position is extracted from the game files (scenes + map prefab), not copied from wikis.
- **How to get it:** boss/arena/cage hints, required abilities (Clawline, Silk Soar, Cling Grip…), Act 3-only items and other conditions.
- **Shops:** what each vendor sells and the price.
- **Languages:** English, Español, Français, Deutsch, Italiano, Português (Brasil), Русский, 日本語, 한국어, 简体中文, 繁體中文 — official item, area and character names from the game.
- **In-game mod (BepInEx 5):** item icons on the in-game map, collected items hidden automatically from your save, **F9** lists what is still missing in your current area in your game language.
- **Updates and DLC:** the data is regenerated from the installed game with the scripts in `tools/`, so new areas and items from patches or DLC can be added by re-running them.

Keywords: Silksong map, Silksong 100%, Silksong guide, Silksong interactive map, Silksong collectibles, Silksong mask shards, Silksong spool fragments, Silksong fleas, Silksong crests, Silksong tools, Silksong DLC, Silksong mod.

Fan-made, not affiliated with or endorsed by Team Cherry. The map art, icons and game texts are (c) Team Cherry; see
`LICENSE` and `NOTICE.md`.

## Install the mod
1. Install [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) in the game folder and start the game once.
2. Download `Silksong100Map.zip` from [Releases](https://github.com/mrtinotano/SilksongCompletionMap/releases/latest) and unzip it into `BepInEx/plugins/Silksong100Map/`.
3. Open the inventory map. Keys: **F6** markers on/off · **F7** extras · **F9** what is missing in this area · **F10** show collected too.

## Feedback
Found an item in the wrong place, a missing one, or have an idea? [Open an issue](https://github.com/mrtinotano/SilksongCompletionMap/issues/new/choose) (there is a form for each).

## Support
The map and the mod are free and have no ads. If they helped you get your 100% and you want to thank the work, you can
[buy me a coffee on Ko-fi](https://ko-fi.com/adriamartin). Thank you!

<a href="https://ko-fi.com/adriamartin"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Buy me a coffee on Ko-fi"></a>

---

## Español

Mapa interactivo para completar **Hollow Knight: Silksong** al 100%, con web/app instalable y un mod que pinta los coleccionables dentro del mapa del propio juego.

**🌐 Web / app:** https://mrtinotano.github.io/SilksongCompletionMap/web/

Todo el dataset sale **directamente de los archivos del juego** (escenas Addressables + prefab del mapa), no de wikis: posiciones reales de cada objeto en su sala.

## Qué incluye

| Carpeta | Contenido |
|---|---|
| `web/` | Mapa interactivo (HTML + JS sin dependencias). Instalable como app (PWA) y funciona sin conexión tras la primera visita. |
| `web/data/` | `items.json` (382 ubicaciones), `rooms.json` (826 salas), `map.json` (rótulos de zona), `shops.json` (86 objetos de tienda), `i18n/` (11 idiomas). |
| `web/img/` | `map.webp` (el mapa del juego, sala a sala) e `icons/` (iconos de los objetos). |
| `mod/` | Plugin BepInEx 5 que dibuja los puntos en el mapa del juego. |
| `tools/` | Scripts Python (UnityPy) que regeneran los datos desde tu instalación del juego. |

### Categorías

Fragmentos de máscara · fragmentos de carrete · pulgas perdidas · herramientas · emblemas · habilidades y hechizos de seda · corazones de seda · medallones de memoria · reliquias · recuerdos · mapas · metal de fabricación · aceite pálido · llaves. Extras (ocultos por defecto): bancos, campanovía, rosarios, fragmentos de concha, Shakra.

La pestaña **Tiendas** lista lo que se compra (máscaras, carretes, herramientas, bolsas, kits…) con vendedor y precio.

## Web

- El mapa es **el del propio juego**: cada sala con su dibujo y el color de su zona, y los rótulos de zona como en el juego.
- Cada objeto se muestra con **su icono del juego**.
- **11 idiomas**, los mismos que el juego (español, inglés, francés, alemán, italiano, portugués de Brasil, ruso, japonés, coreano, chino simplificado y tradicional). Los nombres de objetos, zonas, habilidades y vendedores son los oficiales de cada idioma; se elige arriba a la izquierda.
- Rueda para zoom, arrastrar para mover, clic en un icono para ver detalles, doble clic para marcarlo como recogido.
- El progreso se guarda en el navegador; se puede exportar/importar en JSON.
- En local: `python -m http.server` en la raíz del repo y abre `http://localhost:8000/web/`.

## Mod (en el juego)

1. Instala [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) en la carpeta del juego y arranca el juego una vez.
2. Descarga `Silksong100Map.zip` de [Releases](https://github.com/mrtinotano/SilksongCompletionMap/releases) y descomprímelo en `BepInEx/plugins/Silksong100Map/` (`Silksong100Map.dll`, `items.tsv`, `areas.tsv` y `texts.tsv`).
3. Abre el mapa del inventario.

Cada objeto se dibuja con **su propio icono del juego** (o un punto de color si no tiene) y **lo que ya tienes se oculta solo**, leyendo tu partida: banderas de cada sala, variables de PlayerData (pulgas, habilidades, mapas) y el estado de herramientas, emblemas, reliquias y recuerdos.

Teclas: **F6** muestra/oculta los marcadores · **F7** alterna extras (bancos, rosarios…) · **F8** escribe un diagnóstico en el log · **F9** panel con lo pendiente en tu zona y cómo conseguirlo · **F10** muestra también lo ya recogido.

El panel F9 sale en el idioma que tengas puesto en el juego (los mismos 11 idiomas que la web).

Compilar: `powershell -File mod/build.ps1` (usa el `csc.exe` de .NET Framework; no necesita SDK).

## Regenerar los datos

```powershell
pip install UnityPy TypeTreeGeneratorAPI Pillow cryptography
cd tools
python index_assets.py; python extract.py; python mapx.py
python build_data.py .; python shops.py .
python mapimg.py; python icons.py; python i18n.py .; python ogimage.py
```

## Limitaciones conocidas

- Los objetos que se obtienen por misiones, jefes o diálogos sin un objeto físico en la escena no aparecen en el mapa (las compras sí, en la pestaña Tiendas).
- Las pistas de «Cómo conseguirlo» salen de los datos del juego (jefe de la sala, arena, jaula, condiciones de activación, anillas de garfio o plataformas de supersalto en la sala); no son una guía escrita a mano.
- Las salas sin dibujo en el mapa del juego (santuarios, salas pequeñas) se marcan con un contorno discontinuo de tamaño estimado.
- Los textos que no vienen del juego (interfaz, categorías, pistas y condiciones) son traducciones propias; los nombres de objetos, zonas, jefes y personajes son los oficiales.
- Dos corazones de seda, bancos, alijos de rosarios y Shakra no tienen forma de detectarse como recogidos y siempre se ven.

## Apoya el proyecto

El mapa y el mod son gratis y sin anuncios. Si te han ayudado y quieres agradecer el trabajo, puedes
[invitarme a un café en Ko-fi](https://ko-fi.com/adriamartin). ¡Gracias!

## Licencia

El código es MIT (`LICENSE`). Proyecto de fans sin relación con Team Cherry. El dibujo del mapa, los iconos y los textos traducidos se extraen de los archivos del juego y son propiedad de Team Cherry.

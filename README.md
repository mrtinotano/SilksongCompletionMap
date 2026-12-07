# Silksong 100% — Mapa interactivo

Mapa interactivo para completar **Hollow Knight: Silksong** al 100%, con web/app instalable y un mod que pinta los coleccionables dentro del mapa del propio juego.

**🌐 Web / app:** https://mrtinotano.github.io/SilksongCompletionMap/

Todo el dataset sale **directamente de los archivos del juego** (escenas Addressables + prefab del mapa), no de wikis: posiciones reales de cada objeto en su sala.

## Qué incluye

| Carpeta | Contenido |
|---|---|
| `web/` | Mapa interactivo (HTML + JS sin dependencias). Instalable como app (PWA) y funciona sin conexión tras la primera visita. |
| `web/data/` | `items.json` (384 ubicaciones), `rooms.json` (826 salas del mapa), `shops.json` (86 objetos de tienda). |
| `mod/` | Plugin BepInEx 5 que dibuja los puntos en el mapa del juego. |
| `tools/` | Scripts Python (UnityPy) que regeneran los datos desde tu instalación del juego. |

### Categorías

Fragmentos de máscara · fragmentos de carrete · pulgas perdidas · herramientas · emblemas · habilidades y hechizos de seda · corazones de seda · medallones de memoria · reliquias · recuerdos · mapas · metal de fabricación · aceite pálido · llaves. Extras (ocultos por defecto): bancos, campanovía, rosarios, fragmentos de concha, Shakra.

La pestaña **Tiendas** lista lo que se compra (máscaras, carretes, herramientas, bolsas, kits…) con vendedor y precio.

## Web

- Rueda para zoom, arrastrar para mover, clic en un punto para ver detalles, doble clic para marcarlo como recogido.
- El progreso se guarda en el navegador; se puede exportar/importar en JSON.
- En local: `python -m http.server` en la raíz del repo y abre `http://localhost:8000/web/`.

## Mod (en el juego)

1. Instala [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) en la carpeta del juego y arranca el juego una vez.
2. Descarga `Silksong100Map.zip` de [Releases](https://github.com/mrtinotano/SilksongCompletionMap/releases) y descomprímelo en `BepInEx/plugins/Silksong100Map/` (`Silksong100Map.dll` + `items.tsv`).
3. Abre el mapa del inventario.

Teclas: **F6** muestra/oculta los puntos · **F7** alterna extras (bancos, rosarios…) · **F8** escribe un diagnóstico en el log.

Compilar: `powershell -File mod/build.ps1` (usa el `csc.exe` de .NET Framework; no necesita SDK).

## Regenerar los datos

```powershell
pip install UnityPy TypeTreeGeneratorAPI
cd tools
python index_assets.py; python extract.py; python extract2.py; python mapx.py
python build_data.py .; python shops.py .
```

## Limitaciones conocidas

- Los objetos que se obtienen por misiones, jefes o diálogos sin un objeto físico en la escena no aparecen en el mapa (las compras sí, en la pestaña Tiendas).
- Algunos santuarios de habilidad y emblemas no tienen nombre concreto porque el juego asigna la recompensa dentro de la FSM.
- Las salas sin sprite de mapa (santuarios, salas pequeñas) se dibujan con tamaño estimado (borde discontinuo).
- Los nombres de objetos son los internos del juego (en inglés); las zonas usan los nombres oficiales en español.
- El mod aún no detecta qué has recogido: muestra todos los puntos.

Proyecto de fans sin relación con Team Cherry. No incluye ningún recurso gráfico ni de audio del juego.

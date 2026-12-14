"""Writes README.md (English) and readme/README.<lang>.md in the game's other 10 languages, from one layout.
Category names come from ui.json, so they match the map. Run: python readme.py (from tools/)."""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
UI = json.load(open(os.path.join(ROOT, "tools", "ui.json"), encoding="utf-8"))
REPO = "https://github.com/mrtinotano/SilksongCompletionMap"
WEB = "https://mrtinotano.github.io/SilksongCompletionMap/web/"
KOFI = "https://ko-fi.com/adriamartin"
REL, ISS = REPO + "/releases/latest", REPO + "/issues/new/choose"
CATS = ["mask", "spool", "flea", "tool", "crest", "ability", "silkheart", "locket", "relic", "memento", "map", "craftmetal", "paleoil", "key"]
FILES = {"EN": "README.md", "ES": "readme/README.es.md", "FR": "readme/README.fr.md", "DE": "readme/README.de.md",
         "IT": "readme/README.it.md", "PT": "readme/README.pt.md", "RU": "readme/README.ru.md", "JA": "readme/README.ja.md",
         "KO": "readme/README.ko.md", "ZH": "readme/README.zh.md", "ZH_TW": "readme/README.zh-TW.md"}

# Per language: tagline, nav, sections. {cats} {web} {rel} {iss} {kofi} {r} are filled in below.
T = {
"EN": dict(
 tag="Hollow Knight: Silksong interactive map, 100% completion guide and in-game mod.",
 tag2="Every collectible on the game's own map, with the game's own icons and how to get each one, in the game's 11 languages.",
 nav=["Interactive map", "Download the mod", "Report a wrong item", "Donate"],
 high="Highlights",
 bullets=["**Every collectible for 100%:** {cats}.",
  "**The game's own map and icons:** each room drawn as in the game, each item with its in-game icon. Positions are read from the game files, not copied from wikis.",
  "**How to get each one:** boss, arena or cage, required abilities, Act 3 only items and other conditions; and a {shops} tab with what each vendor sells and the price.",
  "**Every wish (side quest)** in a {wishes} tab: who gives it, act and requirements, where to find what it asks for, and the reward.",
  "**In the game's 11 languages**, with the official names of items, areas and characters.",
  "**Progress saved** in your browser, with export and import. Installable as an app; works offline.",
  "**In-game mod (BepInEx 5):** the same icons on Silksong's own map, collected items hidden on their own from your save, and **F9** lists what is still missing in your area."],
 fan="Fan-made, not affiliated with or endorsed by Team Cherry. The map art, icons and game texts are (c) Team Cherry; see [LICENSE]({r}LICENSE) and [NOTICE.md]({r}NOTICE.md).",
 web_h="Web map",
 web=["Open it at [{web}]({web}) and pick your language at the top left.",
  "Wheel to zoom, drag to move, click an icon for details, double-click to tick it off.",
  "Extras hidden by default: benches, rosaries, shell shards and others."],
 mod_h="In-game mod",
 mod=["Install [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) in the game folder and start the game once.",
  "Download `Silksong100Map.zip` from [Releases]({rel}) and unzip it into `BepInEx/plugins/Silksong100Map/`.",
  "Open the map in the inventory."],
 auto="What you already have hides on its own: the mod reads your save (room flags, fleas, abilities, maps, tools, crests, relics and mementos). The F9 panel follows the game's language.",
 keys="- **F6**: show or hide all of the mod's markers.\n- **F7**: also show the extras you don't need for 100%: benches, rosary caches, shell shards, Bellway stations, Shakra (the map seller) and quest items. Press again to hide them.\n- **F8**: write a diagnostic to `Player.log` with the markers currently visible. Only useful when reporting a bug.\n- **F9**: open a panel with what you still lack in the area you are in and how to get each item. Press again to close it. Below it, the wishes you have in progress, with a tip and their reward; the items they ask for also show on the map while they are in progress.\n- **F10**: also show what you lack in rooms you have not discovered yet (normally an item appears once its room is on your map). What you already have never shows. It turns off every time you start the game.",
 lim_h="Known limitations",
 lims=["Items given by quests, bosses or dialogue with no object in the room are not on the map (purchases are, in the {shops} tab).",
  "How to get each item is summarized from [hollowknight.wiki](https://hollowknight.wiki); the extra hints (room boss, arena, cage, conditions) come from the game's data.",
  "Rooms the game's map does not draw show as a dashed outline of estimated size.",
  "Benches, rosary caches and Shakra cannot be detected as collected: with F7 on, they always show.",
  "Texts not taken from the game (interface, hints and conditions) are our own translations."],
 fb_h="Feedback",
 fb="An item in the wrong place, a missing one, or an idea? [Open an issue]({iss}) (there is a form for each).",
 dev_h="For developers",
 dev="Everything comes from the installed game: the scripts in `tools/` (Python, UnityPy) regenerate the data, so new items and areas from patches or DLC can be added by running them again.",
 cols=["Folder", "Contents"],
 rows=["The interactive map (HTML and JS, no dependencies), installable as an app.",
  "`items.json` ({n} places), `rooms.json`, `map.json`, `shops.json` and `i18n/` (11 languages).",
  "`map.webp` (the game's map) and `icons/`.",
  "The BepInEx 5 plugin: `powershell -File mod/build.ps1` builds it with .NET Framework's `csc.exe` (no SDK needed).",
  "The scripts that read the game files; `readme.py` writes these READMEs."],
 local="Run the web locally: `python -m http.server` at the repo root, then open `http://localhost:8000/web/`.",
 regen="Regenerate the data:",
 sup_h="Support",
 sup="The map and the mod are free and have no ads. If they helped you reach 100% and you want to thank the work, you can [buy me a coffee on Ko-fi]({kofi}). Thank you!"),
"ES": dict(
 tag="Mapa interactivo de Hollow Knight: Silksong, guía para el 100% y mod para el juego.",
 tag2="Todos los coleccionables en el mapa del propio juego, con sus iconos y cómo conseguir cada uno, en los 11 idiomas del juego.",
 nav=["Mapa interactivo", "Descargar el mod", "Avisar de un objeto mal puesto", "Donar"],
 high="Lo que incluye",
 bullets=["**Todos los coleccionables del 100%:** {cats}.",
  "**El mapa y los iconos del propio juego:** cada sala dibujada como en el juego y cada objeto con su icono. Las posiciones salen de los archivos del juego, no de wikis.",
  "**Cómo conseguir cada uno:** jefe, arena o jaula, habilidades necesarias, objetos solo del Acto 3 y otras condiciones; y una pestaña de {shops} con lo que vende cada vendedor y su precio.",
  "**Todos los deseos (misiones secundarias)** en una pestaña de {wishes}: quién los da, acto y requisitos, dónde está lo que piden y la recompensa.",
  "**En los 11 idiomas del juego**, con los nombres oficiales de objetos, zonas y personajes.",
  "**Progreso guardado** en el navegador, con exportar e importar. Instalable como app; funciona sin conexión.",
  "**Mod para el juego (BepInEx 5):** los mismos iconos en el mapa de Silksong, lo recogido se oculta solo leyendo tu partida, y **F9** lista lo que te falta en tu zona."],
 fan="Proyecto de fans, sin relación con Team Cherry ni respaldado por ellos. El dibujo del mapa, los iconos y los textos del juego son (c) Team Cherry; ver [LICENSE]({r}LICENSE) y [NOTICE.md]({r}NOTICE.md).",
 web_h="Mapa web",
 web=["Ábrelo en [{web}]({web}) y elige tu idioma arriba a la izquierda.",
  "Rueda para zoom, arrastrar para mover, clic en un icono para ver detalles, doble clic para marcarlo.",
  "Extras ocultos por defecto: bancos, rosarios, fragmentos de concha y otros."],
 mod_h="Mod para el juego",
 mod=["Instala [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) en la carpeta del juego y arranca el juego una vez.",
  "Descarga `Silksong100Map.zip` de [Releases]({rel}) y descomprímelo en `BepInEx/plugins/Silksong100Map/`.",
  "Abre el mapa del inventario."],
 auto="Lo que ya tienes se oculta solo: el mod lee tu partida (banderas de sala, pulgas, habilidades, mapas, herramientas, emblemas, reliquias y recuerdos). El panel F9 sale en el idioma del juego.",
 keys="- **F6**: muestra u oculta todos los marcadores del mod.\n- **F7**: muestra también los extras que no hacen falta para el 100%: bancos, alijos de rosarios, fragmentos de coraza, estaciones de la Vía Campana, Shakra (la vendedora de mapas) y objetos de misiones. Púlsala otra vez para ocultarlos.\n- **F8**: escribe un diagnóstico en `Player.log` con los marcadores visibles. Solo sirve para informar de un fallo.\n- **F9**: abre un panel con lo que te falta en la zona en la que estás y cómo conseguir cada cosa. Púlsala otra vez para cerrarlo. Debajo, los deseos que tienes en curso, con un consejo y su recompensa; los objetos que piden también salen en el mapa mientras están en curso.\n- **F10**: muestra también lo que te falta en salas que aún no has descubierto (normalmente algo aparece cuando su sala ya está en tu mapa). Lo que ya tienes no sale nunca. Se desactiva cada vez que abres el juego.",
 lim_h="Limitaciones conocidas",
 lims=["Los objetos que dan misiones, jefes o diálogos sin un objeto en la sala no están en el mapa (las compras sí, en la pestaña {shops}).",
  "Cómo conseguir cada objeto está resumido de [hollowknight.wiki](https://hollowknight.wiki); las pistas extra (jefe de la sala, arena, jaula, condiciones) salen de los datos del juego.",
  "Las salas que el mapa del juego no dibuja se muestran con un contorno discontinuo de tamaño estimado.",
  "Los bancos, los alijos de rosarios y Shakra no se pueden detectar como recogidos: con F7 activado se ven siempre.",
  "Los textos que no vienen del juego (interfaz, pistas y condiciones) son traducciones propias."],
 fb_h="Comentarios",
 fb="¿Un objeto mal puesto, uno que falta o una idea? [Abre un issue]({iss}) (hay un formulario para cada caso).",
 dev_h="Para desarrolladores",
 dev="Todo sale del juego instalado: los scripts de `tools/` (Python, UnityPy) regeneran los datos, así que los objetos y zonas nuevos de parches o DLC se añaden volviéndolos a ejecutar.",
 cols=["Carpeta", "Contenido"],
 rows=["El mapa interactivo (HTML y JS, sin dependencias), instalable como app.",
  "`items.json` ({n} ubicaciones), `rooms.json`, `map.json`, `shops.json` e `i18n/` (11 idiomas).",
  "`map.webp` (el mapa del juego) e `icons/`.",
  "El plugin de BepInEx 5: `powershell -File mod/build.ps1` lo compila con el `csc.exe` de .NET Framework (no necesita SDK).",
  "Los scripts que leen los archivos del juego; `readme.py` escribe estos README."],
 local="Para la web en local: `python -m http.server` en la raíz del repo y abre `http://localhost:8000/web/`.",
 regen="Regenerar los datos:",
 sup_h="Apoya el proyecto",
 sup="El mapa y el mod son gratis y sin anuncios. Si te han ayudado a llegar al 100% y quieres agradecer el trabajo, puedes [invitarme a un café en Ko-fi]({kofi}). ¡Gracias!"),
"FR": dict(
 tag="Carte interactive de Hollow Knight: Silksong, guide du 100 % et mod en jeu.",
 tag2="Tous les objets à collectionner sur la carte du jeu, avec leurs icônes et comment obtenir chacun, dans les 11 langues du jeu.",
 nav=["Carte interactive", "Télécharger le mod", "Signaler un objet mal placé", "Faire un don"],
 high="Points forts",
 bullets=["**Tous les objets du 100 % :** {cats}.",
  "**La carte et les icônes du jeu :** chaque salle dessinée comme dans le jeu, chaque objet avec son icône. Les positions sont lues dans les fichiers du jeu, pas copiées des wikis.",
  "**Comment obtenir chacun :** boss, arène ou cage, capacités nécessaires, objets de l'acte 3 uniquement et autres conditions ; et un onglet {shops} avec ce que vend chaque marchand et son prix.",
  "**Tous les vœux (quêtes secondaires)** dans un onglet {wishes} : qui les donne, acte et prérequis, où trouver ce qu'ils demandent et la récompense.",
  "**Dans les 11 langues du jeu**, avec les noms officiels des objets, zones et personnages.",
  "**Progression sauvegardée** dans le navigateur, avec export et import. Installable comme application ; fonctionne hors ligne.",
  "**Mod en jeu (BepInEx 5) :** les mêmes icônes sur la carte de Silksong, les objets récupérés masqués automatiquement d'après votre sauvegarde, et **F9** liste ce qui manque dans votre zone."],
 fan="Projet de fan, non affilié à Team Cherry ni approuvé par eux. Le dessin de la carte, les icônes et les textes du jeu sont (c) Team Cherry ; voir [LICENSE]({r}LICENSE) et [NOTICE.md]({r}NOTICE.md).",
 web_h="Carte web",
 web=["Ouvrez-la sur [{web}]({web}) et choisissez votre langue en haut à gauche.",
  "Molette pour zoomer, glisser pour déplacer, clic sur une icône pour les détails, double-clic pour la cocher.",
  "Extras masqués par défaut : bancs, chapelets, éclats de carapace et autres."],
 mod_h="Mod en jeu",
 mod=["Installez [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) dans le dossier du jeu et lancez le jeu une fois.",
  "Téléchargez `Silksong100Map.zip` depuis [Releases]({rel}) et décompressez-le dans `BepInEx/plugins/Silksong100Map/`.",
  "Ouvrez la carte de l'inventaire."],
 auto="Ce que vous avez déjà se masque tout seul : le mod lit votre sauvegarde (drapeaux des salles, puces, capacités, cartes, outils, emblèmes, reliques et souvenirs). Le panneau F9 suit la langue du jeu.",
 keys="- **F6**: affiche ou masque tous les marqueurs du mod.\n- **F7**: affiche aussi les extras inutiles pour le 100 % : bancs, caches de perles, fragments de carapace, stations des Clochevoies, Shakra (la vendeuse de cartes) et objets de quête. Appuyez à nouveau pour les masquer.\n- **F8**: écrit un diagnostic dans `Player.log` avec les marqueurs visibles. Utile seulement pour signaler un bug.\n- **F9**: ouvre un panneau avec ce qui vous manque dans la zone où vous êtes et comment obtenir chaque objet. Appuyez à nouveau pour le fermer. En dessous, les vœux en cours, avec un conseil et leur récompense ; les objets qu'ils demandent apparaissent aussi sur la carte tant qu'ils sont en cours.\n- **F10**: affiche aussi ce qui vous manque dans les salles pas encore découvertes (normalement un objet apparaît quand sa salle est sur votre carte). Ce que vous avez déjà n'apparaît jamais. Se désactive à chaque lancement du jeu.",
 lim_h="Limites connues",
 lims=["Les objets donnés par des quêtes, des boss ou des dialogues sans objet dans la salle ne sont pas sur la carte (les achats oui, dans l'onglet {shops}).",
  "La façon d'obtenir chaque objet est résumée depuis [hollowknight.wiki](https://hollowknight.wiki) ; les indices en plus (boss de la salle, arène, cage, conditions) viennent des données du jeu.",
  "Les salles que la carte du jeu ne dessine pas apparaissent en contour pointillé de taille estimée.",
  "Les bancs, les caches de perles et Shakra ne peuvent pas être détectés comme récupérés : avec F7 activé, ils restent toujours visibles.",
  "Les textes qui ne viennent pas du jeu (interface, indices et conditions) sont nos propres traductions."],
 fb_h="Retours",
 fb="Un objet mal placé, un objet manquant ou une idée ? [Ouvrez une issue]({iss}) (il y a un formulaire pour chaque cas).",
 dev_h="Pour les développeurs",
 dev="Tout vient du jeu installé : les scripts de `tools/` (Python, UnityPy) régénèrent les données, donc les nouveaux objets et zones des mises à jour ou DLC s'ajoutent en les relançant.",
 cols=["Dossier", "Contenu"],
 rows=["La carte interactive (HTML et JS, sans dépendances), installable comme application.",
  "`items.json` ({n} emplacements), `rooms.json`, `map.json`, `shops.json` et `i18n/` (11 langues).",
  "`map.webp` (la carte du jeu) et `icons/`.",
  "Le plugin BepInEx 5 : `powershell -File mod/build.ps1` le compile avec le `csc.exe` de .NET Framework (pas besoin de SDK).",
  "Les scripts qui lisent les fichiers du jeu ; `readme.py` écrit ces README."],
 local="Pour la web en local : `python -m http.server` à la racine du dépôt, puis ouvrez `http://localhost:8000/web/`.",
 regen="Régénérer les données :",
 sup_h="Soutenir le projet",
 sup="La carte et le mod sont gratuits et sans publicité. S'ils vous ont aidé à atteindre le 100 % et que vous voulez remercier le travail, vous pouvez [m'offrir un café sur Ko-fi]({kofi}). Merci !"),
"DE": dict(
 tag="Interaktive Karte zu Hollow Knight: Silksong, 100-%-Guide und Mod im Spiel.",
 tag2="Alle Sammelobjekte auf der Karte des Spiels, mit den Icons des Spiels und wie man sie bekommt, in den 11 Sprachen des Spiels.",
 nav=["Interaktive Karte", "Mod herunterladen", "Falsches Objekt melden", "Spenden"],
 high="Highlights",
 bullets=["**Alle Sammelobjekte für 100 %:** {cats}.",
  "**Die Karte und Icons des Spiels:** jeder Raum wie im Spiel gezeichnet, jedes Objekt mit seinem Icon. Die Positionen stammen aus den Spieldateien, nicht aus Wikis.",
  "**Wie man es bekommt:** Boss, Arena oder Käfig, benötigte Fähigkeiten, Objekte nur in Akt 3 und andere Bedingungen; dazu ein Tab {shops} mit dem Angebot jedes Händlers und den Preisen.",
  "**Alle Wünsche (Nebenquests)** in einem Tab {wishes}: wer sie vergibt, Akt und Voraussetzungen, wo das Verlangte zu finden ist und die Belohnung.",
  "**In den 11 Sprachen des Spiels**, mit den offiziellen Namen von Objekten, Gebieten und Figuren.",
  "**Fortschritt gespeichert** im Browser, mit Export und Import. Als App installierbar; funktioniert offline.",
  "**Mod im Spiel (BepInEx 5):** dieselben Icons auf Silksongs eigener Karte, Gesammeltes wird anhand deines Spielstands von selbst ausgeblendet, und **F9** zeigt, was in deinem Gebiet noch fehlt."],
 fan="Fanprojekt, nicht mit Team Cherry verbunden oder von ihnen unterstützt. Kartengrafik, Icons und Spieltexte sind (c) Team Cherry; siehe [LICENSE]({r}LICENSE) und [NOTICE.md]({r}NOTICE.md).",
 web_h="Webkarte",
 web=["Öffne sie unter [{web}]({web}) und wähle oben links deine Sprache.",
  "Mausrad zum Zoomen, Ziehen zum Verschieben, Klick auf ein Icon für Details, Doppelklick zum Abhaken.",
  "Standardmäßig ausgeblendete Extras: Bänke, Rosenkränze, Panzerscherben und anderes."],
 mod_h="Mod im Spiel",
 mod=["Installiere [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) im Spielordner und starte das Spiel einmal.",
  "Lade `Silksong100Map.zip` von [Releases]({rel}) herunter und entpacke es nach `BepInEx/plugins/Silksong100Map/`.",
  "Öffne die Karte im Inventar."],
 auto="Was du schon hast, wird von selbst ausgeblendet: Der Mod liest deinen Spielstand (Raum-Flags, Flöhe, Fähigkeiten, Karten, Werkzeuge, Wappen, Relikte und Andenken). Das F9-Fenster folgt der Spielsprache.",
 keys="- **F6**: blendet alle Markierungen des Mods ein oder aus.\n- **F7**: zeigt auch die Extras, die für 100 % nicht nötig sind: Bänke, Rosenkranzperlen-Verstecke, Panzersplitter, Glockenweg-Stationen, Shakra (die Kartenverkäuferin) und Questgegenstände. Erneut drücken blendet sie aus.\n- **F8**: schreibt eine Diagnose mit den sichtbaren Markierungen in `Player.log`. Nur nützlich, um einen Fehler zu melden.\n- **F9**: öffnet ein Fenster mit dem, was dir im aktuellen Gebiet noch fehlt, und wie man es bekommt. Erneut drücken schließt es. Darunter die laufenden Wünsche mit Tipp und Belohnung; die verlangten Gegenstände erscheinen dann auch auf der Karte.\n- **F10**: zeigt auch, was in noch nicht entdeckten Räumen fehlt (normalerweise erscheint etwas, sobald sein Raum auf deiner Karte ist). Was du schon hast, wird nie angezeigt. Wird bei jedem Spielstart ausgeschaltet.",
 lim_h="Bekannte Einschränkungen",
 lims=["Objekte aus Quests, von Bossen oder aus Dialogen ohne Objekt im Raum sind nicht auf der Karte (Käufe schon, im Tab {shops}).",
  "Wie man jeden Gegenstand bekommt, ist aus [hollowknight.wiki](https://hollowknight.wiki) zusammengefasst; die zusätzlichen Hinweise (Boss des Raums, Arena, Käfig, Bedingungen) stammen aus den Spieldaten.",
  "Räume, die die Spielkarte nicht zeichnet, erscheinen als gestrichelter Umriss geschätzter Größe.",
  "Bänke, Rosenkranzperlen-Verstecke und Shakra lassen sich nicht als gesammelt erkennen: Mit F7 bleiben sie immer sichtbar.",
  "Texte, die nicht aus dem Spiel stammen (Oberfläche, Hinweise und Bedingungen), sind eigene Übersetzungen."],
 fb_h="Feedback",
 fb="Ein Objekt am falschen Ort, eines fehlt oder eine Idee? [Erstelle ein Issue]({iss}) (für jeden Fall gibt es ein Formular).",
 dev_h="Für Entwickler",
 dev="Alles stammt aus dem installierten Spiel: Die Skripte in `tools/` (Python, UnityPy) erzeugen die Daten neu, sodass neue Objekte und Gebiete aus Patches oder DLC durch erneutes Ausführen hinzukommen.",
 cols=["Ordner", "Inhalt"],
 rows=["Die interaktive Karte (HTML und JS, ohne Abhängigkeiten), als App installierbar.",
  "`items.json` ({n} Orte), `rooms.json`, `map.json`, `shops.json` und `i18n/` (11 Sprachen).",
  "`map.webp` (die Spielkarte) und `icons/`.",
  "Das BepInEx-5-Plugin: `powershell -File mod/build.ps1` baut es mit dem `csc.exe` von .NET Framework (kein SDK nötig).",
  "Die Skripte, die die Spieldateien lesen; `readme.py` schreibt diese READMEs."],
 local="Die Webseite lokal: `python -m http.server` im Repo-Stamm, dann `http://localhost:8000/web/` öffnen.",
 regen="Daten neu erzeugen:",
 sup_h="Unterstützen",
 sup="Karte und Mod sind kostenlos und werbefrei. Wenn sie dir zu 100 % verholfen haben und du dich bedanken möchtest, kannst du [mir auf Ko-fi einen Kaffee spendieren]({kofi}). Danke!"),
"IT": dict(
 tag="Mappa interattiva di Hollow Knight: Silksong, guida al 100% e mod per il gioco.",
 tag2="Tutti i collezionabili sulla mappa del gioco, con le icone del gioco e come ottenerli, nelle 11 lingue del gioco.",
 nav=["Mappa interattiva", "Scarica la mod", "Segnala un oggetto sbagliato", "Dona"],
 high="In evidenza",
 bullets=["**Tutti i collezionabili del 100%:** {cats}.",
  "**La mappa e le icone del gioco:** ogni stanza disegnata come nel gioco, ogni oggetto con la sua icona. Le posizioni sono lette dai file del gioco, non copiate dalle wiki.",
  "**Come ottenerli:** boss, arena o gabbia, abilità necessarie, oggetti solo dell'Atto 3 e altre condizioni; e una scheda {shops} con ciò che vende ogni mercante e il prezzo.",
  "**Tutti i desideri (missioni secondarie)** in una scheda {wishes}: chi li assegna, atto e requisiti, dove trovare ciò che chiedono e la ricompensa.",
  "**Nelle 11 lingue del gioco**, con i nomi ufficiali di oggetti, zone e personaggi.",
  "**Progressi salvati** nel browser, con esportazione e importazione. Installabile come app; funziona offline.",
  "**Mod per il gioco (BepInEx 5):** le stesse icone sulla mappa di Silksong, gli oggetti raccolti nascosti da soli leggendo il salvataggio, e **F9** elenca cosa manca nella tua zona."],
 fan="Progetto di fan, non affiliato né approvato da Team Cherry. Il disegno della mappa, le icone e i testi del gioco sono (c) Team Cherry; vedi [LICENSE]({r}LICENSE) e [NOTICE.md]({r}NOTICE.md).",
 web_h="Mappa web",
 web=["Aprila su [{web}]({web}) e scegli la lingua in alto a sinistra.",
  "Rotellina per lo zoom, trascina per spostarti, clic su un'icona per i dettagli, doppio clic per spuntarla.",
  "Extra nascosti per impostazione predefinita: panchine, rosari, frammenti di guscio e altro."],
 mod_h="Mod per il gioco",
 mod=["Installa [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) nella cartella del gioco e avvia il gioco una volta.",
  "Scarica `Silksong100Map.zip` da [Releases]({rel}) ed estrailo in `BepInEx/plugins/Silksong100Map/`.",
  "Apri la mappa dell'inventario."],
 auto="Ciò che hai già si nasconde da solo: la mod legge il salvataggio (flag delle stanze, pulci, abilità, mappe, strumenti, stemmi, reliquie e ricordi). Il pannello F9 segue la lingua del gioco.",
 keys="- **F6**: mostra o nasconde tutti i segnalini della mod.\n- **F7**: mostra anche gli extra che non servono per il 100%: panchine, scorte di grani, schegge di carapace, stazioni della Viacampana, Shakra (la venditrice di mappe) e oggetti delle missioni. Premi di nuovo per nasconderli.\n- **F8**: scrive in `Player.log` una diagnostica con i segnalini visibili. Serve solo per segnalare un bug.\n- **F9**: apre un pannello con ciò che ti manca nella zona in cui ti trovi e come ottenerlo. Premi di nuovo per chiuderlo. Sotto, i desideri in corso, con un consiglio e la ricompensa; gli oggetti richiesti appaiono anche sulla mappa finché sono in corso.\n- **F10**: mostra anche ciò che manca nelle stanze non ancora scoperte (di solito un oggetto appare quando la sua stanza è sulla tua mappa). Ciò che hai già non appare mai. Si disattiva a ogni avvio del gioco.",
 lim_h="Limiti noti",
 lims=["Gli oggetti dati da missioni, boss o dialoghi senza un oggetto nella stanza non sono sulla mappa (gli acquisti sì, nella scheda {shops}).",
  "Come ottenere ogni oggetto è riassunto da [hollowknight.wiki](https://hollowknight.wiki); gli indizi extra (boss della stanza, arena, gabbia, condizioni) vengono dai dati del gioco.",
  "Le stanze che la mappa del gioco non disegna appaiono come un contorno tratteggiato di dimensione stimata.",
  "Le panchine, le scorte di grani e Shakra non si possono rilevare come raccolti: con F7 attivo restano sempre visibili.",
  "I testi che non vengono dal gioco (interfaccia, indizi e condizioni) sono traduzioni nostre."],
 fb_h="Segnalazioni",
 fb="Un oggetto nel posto sbagliato, uno mancante o un'idea? [Apri una issue]({iss}) (c'è un modulo per ogni caso).",
 dev_h="Per sviluppatori",
 dev="Tutto viene dal gioco installato: gli script in `tools/` (Python, UnityPy) rigenerano i dati, quindi nuovi oggetti e zone di patch o DLC si aggiungono rieseguendoli.",
 cols=["Cartella", "Contenuto"],
 rows=["La mappa interattiva (HTML e JS, senza dipendenze), installabile come app.",
  "`items.json` ({n} posizioni), `rooms.json`, `map.json`, `shops.json` e `i18n/` (11 lingue).",
  "`map.webp` (la mappa del gioco) e `icons/`.",
  "Il plugin BepInEx 5: `powershell -File mod/build.ps1` lo compila con il `csc.exe` di .NET Framework (nessun SDK necessario).",
  "Gli script che leggono i file del gioco; `readme.py` scrive questi README."],
 local="Per la web in locale: `python -m http.server` nella radice del repo, poi apri `http://localhost:8000/web/`.",
 regen="Rigenerare i dati:",
 sup_h="Sostieni il progetto",
 sup="La mappa e la mod sono gratuite e senza pubblicità. Se ti hanno aiutato a raggiungere il 100% e vuoi ringraziare il lavoro, puoi [offrirmi un caffè su Ko-fi]({kofi}). Grazie!"),
"PT": dict(
 tag="Mapa interativo de Hollow Knight: Silksong, guia de 100% e mod para o jogo.",
 tag2="Todos os colecionáveis no mapa do próprio jogo, com os ícones do jogo e como conseguir cada um, nos 11 idiomas do jogo.",
 nav=["Mapa interativo", "Baixar o mod", "Avisar de um item errado", "Doar"],
 high="Destaques",
 bullets=["**Todos os colecionáveis do 100%:** {cats}.",
  "**O mapa e os ícones do próprio jogo:** cada sala desenhada como no jogo, cada item com seu ícone. As posições vêm dos arquivos do jogo, não de wikis.",
  "**Como conseguir cada um:** chefe, arena ou jaula, habilidades necessárias, itens só do Ato 3 e outras condições; e uma aba {shops} com o que cada vendedor vende e o preço.",
  "**Todos os desejos (missões secundárias)** em uma aba {wishes}: quem os dá, ato e requisitos, onde achar o que pedem e a recompensa.",
  "**Nos 11 idiomas do jogo**, com os nomes oficiais de itens, áreas e personagens.",
  "**Progresso salvo** no navegador, com exportar e importar. Instalável como app; funciona offline.",
  "**Mod para o jogo (BepInEx 5):** os mesmos ícones no mapa do Silksong, itens coletados ocultos sozinhos lendo o seu save, e **F9** lista o que ainda falta na sua área."],
 fan="Projeto de fã, sem afiliação nem aprovação da Team Cherry. O desenho do mapa, os ícones e os textos do jogo são (c) Team Cherry; veja [LICENSE]({r}LICENSE) e [NOTICE.md]({r}NOTICE.md).",
 web_h="Mapa web",
 web=["Abra em [{web}]({web}) e escolha seu idioma no canto superior esquerdo.",
  "Roda para zoom, arraste para mover, clique num ícone para detalhes, clique duplo para marcar.",
  "Extras ocultos por padrão: bancos, rosários, fragmentos de concha e outros."],
 mod_h="Mod para o jogo",
 mod=["Instale o [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) na pasta do jogo e abra o jogo uma vez.",
  "Baixe `Silksong100Map.zip` em [Releases]({rel}) e extraia em `BepInEx/plugins/Silksong100Map/`.",
  "Abra o mapa do inventário."],
 auto="O que você já tem se oculta sozinho: o mod lê o seu save (flags das salas, pulgas, habilidades, mapas, ferramentas, brasões, relíquias e lembranças). O painel F9 segue o idioma do jogo.",
 keys="- **F6**: mostra ou oculta todos os marcadores do mod.\n- **F7**: mostra também os extras que não são necessários para os 100%: bancos, esconderijos de rosários, fragmentos de carapaça, estações da Via Campanária, Shakra (a vendedora de mapas) e itens de missões. Pressione de novo para ocultá-los.\n- **F8**: grava em `Player.log` um diagnóstico com os marcadores visíveis. Só serve para relatar um bug.\n- **F9**: abre um painel com o que falta na área em que você está e como conseguir cada item. Pressione de novo para fechar. Abaixo, os desejos em andamento, com uma dica e a recompensa; os itens que eles pedem também aparecem no mapa enquanto estão em andamento.\n- **F10**: mostra também o que falta em salas ainda não descobertas (normalmente um item aparece quando a sala dele já está no seu mapa). O que você já tem nunca aparece. Desliga toda vez que você abre o jogo.",
 lim_h="Limitações conhecidas",
 lims=["Itens dados por missões, chefes ou diálogos sem um objeto na sala não estão no mapa (as compras estão, na aba {shops}).",
  "Como conseguir cada item é resumido da [hollowknight.wiki](https://hollowknight.wiki); as dicas extras (chefe da sala, arena, jaula, condições) vêm dos dados do jogo.",
  "Salas que o mapa do jogo não desenha aparecem como um contorno tracejado de tamanho estimado.",
  "Bancos, esconderijos de rosários e Shakra não podem ser detectados como coletados: com F7 ativado, sempre aparecem.",
  "Os textos que não vêm do jogo (interface, dicas e condições) são traduções próprias."],
 fb_h="Comentários",
 fb="Um item no lugar errado, um que falta ou uma ideia? [Abra uma issue]({iss}) (há um formulário para cada caso).",
 dev_h="Para desenvolvedores",
 dev="Tudo vem do jogo instalado: os scripts em `tools/` (Python, UnityPy) regeneram os dados, então novos itens e áreas de patches ou DLC entram ao executá-los de novo.",
 cols=["Pasta", "Conteúdo"],
 rows=["O mapa interativo (HTML e JS, sem dependências), instalável como app.",
  "`items.json` ({n} locais), `rooms.json`, `map.json`, `shops.json` e `i18n/` (11 idiomas).",
  "`map.webp` (o mapa do jogo) e `icons/`.",
  "O plugin BepInEx 5: `powershell -File mod/build.ps1` o compila com o `csc.exe` do .NET Framework (sem SDK).",
  "Os scripts que leem os arquivos do jogo; `readme.py` escreve estes READMEs."],
 local="Para a web local: `python -m http.server` na raiz do repositório e abra `http://localhost:8000/web/`.",
 regen="Regenerar os dados:",
 sup_h="Apoie o projeto",
 sup="O mapa e o mod são grátis e sem anúncios. Se eles te ajudaram a chegar aos 100% e você quer agradecer o trabalho, pode [me pagar um café no Ko-fi]({kofi}). Obrigado!"),
"RU": dict(
 tag="Интерактивная карта Hollow Knight: Silksong, гайд на 100% и мод для игры.",
 tag2="Все предметы на карте самой игры, с игровыми иконками и способом получения каждого, на 11 языках игры.",
 nav=["Интерактивная карта", "Скачать мод", "Сообщить об ошибке в предмете", "Поддержать"],
 high="Возможности",
 bullets=["**Все предметы для 100%:** {cats}.",
  "**Карта и иконки самой игры:** каждая комната нарисована как в игре, у каждого предмета своя иконка. Позиции взяты из файлов игры, а не из вики.",
  "**Как получить каждый:** босс, арена или клетка, нужные способности, предметы только в третьем акте и другие условия; плюс вкладка «{shops}» с товарами и ценами каждого торговца.",
  "**Все желания (побочные задания)** во вкладке «{wishes}»: кто их даёт, акт и требования, где найти нужное и награда.",
  "**На 11 языках игры**, с официальными названиями предметов, локаций и персонажей.",
  "**Прогресс сохраняется** в браузере, с экспортом и импортом. Устанавливается как приложение; работает офлайн.",
  "**Мод для игры (BepInEx 5):** те же иконки на карте Silksong, собранное скрывается само по вашему сохранению, а **F9** показывает, чего не хватает в текущей локации."],
 fan="Фанатский проект, не связан с Team Cherry и не одобрен ими. Рисунок карты, иконки и игровые тексты (c) Team Cherry; см. [LICENSE]({r}LICENSE) и [NOTICE.md]({r}NOTICE.md).",
 web_h="Веб-карта",
 web=["Откройте [{web}]({web}) и выберите язык слева вверху.",
  "Колесо — масштаб, перетаскивание — перемещение, клик по иконке — подробности, двойной клик — отметить.",
  "Скрытые по умолчанию дополнения: скамейки, чётки, осколки панциря и прочее."],
 mod_h="Мод для игры",
 mod=["Установите [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64) в папку игры и запустите игру один раз.",
  "Скачайте `Silksong100Map.zip` из [Releases]({rel}) и распакуйте в `BepInEx/plugins/Silksong100Map/`.",
  "Откройте карту в инвентаре."],
 auto="То, что у вас уже есть, скрывается само: мод читает сохранение (флаги комнат, блохи, способности, карты, инструменты, гербы, реликвии и памятные вещи). Панель F9 следует языку игры.",
 keys="- **F6**: показать или скрыть все метки мода.\n- **F7**: показать также дополнения, не нужные для 100%: скамейки, тайники с бусинами, осколки панциря, станции Звонкого пути, Шакру (продавщицу карт) и предметы заданий. Повторное нажатие скрывает их.\n- **F8**: записать в `Player.log` диагностику с видимыми метками. Нужно только для сообщения об ошибке.\n- **F9**: открыть панель с тем, чего не хватает в текущей локации, и как это получить. Повторное нажатие закрывает её. Ниже — желания в процессе, с подсказкой и наградой; нужные для них предметы, пока желание активно, видны и на карте.\n- **F10**: показать также то, чего не хватает в ещё не открытых комнатах (обычно предмет появляется, когда его комната есть на карте). То, что у вас уже есть, не показывается никогда. Выключается при каждом запуске игры.",
 lim_h="Известные ограничения",
 lims=["Предметы за задания, боссов или диалоги без объекта в комнате на карте не отмечены (покупки отмечены, во вкладке «{shops}»).",
  "Как получить каждый предмет — краткое изложение [hollowknight.wiki](https://hollowknight.wiki); дополнительные подсказки (босс комнаты, арена, клетка, условия) взяты из данных игры.",
  "Комнаты, которые карта игры не рисует, показаны пунктирным контуром примерного размера.",
  "Скамейки, тайники с бусинами и Шакру нельзя распознать как собранные: при включённом F7 они видны всегда.",
  "Тексты не из игры (интерфейс, подсказки и условия) переведены нами."],
 fb_h="Обратная связь",
 fb="Предмет не на своём месте, чего-то не хватает или есть идея? [Создайте issue]({iss}) (для каждого случая есть форма).",
 dev_h="Для разработчиков",
 dev="Всё берётся из установленной игры: скрипты в `tools/` (Python, UnityPy) заново создают данные, поэтому новые предметы и локации из патчей или DLC добавляются повторным запуском.",
 cols=["Папка", "Содержимое"],
 rows=["Интерактивная карта (HTML и JS, без зависимостей), устанавливается как приложение.",
  "`items.json` ({n} места), `rooms.json`, `map.json`, `shops.json` и `i18n/` (11 языков).",
  "`map.webp` (карта игры) и `icons/`.",
  "Плагин BepInEx 5: `powershell -File mod/build.ps1` собирает его через `csc.exe` из .NET Framework (SDK не нужен).",
  "Скрипты, читающие файлы игры; `readme.py` пишет эти README."],
 local="Локальный запуск сайта: `python -m http.server` в корне репозитория, затем откройте `http://localhost:8000/web/`.",
 regen="Пересоздать данные:",
 sup_h="Поддержать проект",
 sup="Карта и мод бесплатны и без рекламы. Если они помогли вам пройти игру на 100% и вы хотите поблагодарить, можно [угостить меня кофе на Ko-fi]({kofi}). Спасибо!"),
"JA": dict(
 tag="Hollow Knight: Silksong のインタラクティブマップ、100%攻略ガイド、ゲーム内MOD。",
 tag2="ゲーム本来の地図に全収集物を、ゲームのアイコンと入手方法つきで表示。ゲームと同じ11言語に対応。",
 nav=["インタラクティブマップ", "MODをダウンロード", "間違いを報告", "寄付"],
 high="特長",
 bullets=["**100%に必要な全収集物:** {cats}。",
  "**ゲームの地図とアイコン:** 各部屋をゲームどおりに描画し、各アイテムにゲーム内アイコンを表示。位置はWikiではなくゲームファイルから取得。",
  "**入手方法:** ボス、アリーナ、檻、必要な能力、第3幕限定のアイテムなどの条件。さらに「{shops}」タブで各商人の品物と値段を確認できます。",
  "**すべての願い（サイドクエスト）**を「{wishes}」タブに：依頼主、章と条件、必要なものの場所、報酬。",
  "**ゲームと同じ11言語**に対応し、アイテム・エリア・キャラクターは公式名称。",
  "**進行状況を保存**（ブラウザ内、エクスポート／インポート可）。アプリとしてインストールでき、オフラインでも動作。",
  "**ゲーム内MOD（BepInEx 5）:** Silksong の地図に同じアイコンを表示。入手済みはセーブデータから自動で非表示になり、**F9** で現在のエリアの未入手一覧を表示。"],
 fan="非公式のファンメイド作品で、Team Cherry とは関係なく、承認も受けていません。地図の絵、アイコン、ゲーム内テキストは (c) Team Cherry です。[LICENSE]({r}LICENSE) と [NOTICE.md]({r}NOTICE.md) を参照。",
 web_h="Webマップ",
 web=["[{web}]({web}) を開き、左上で言語を選びます。",
  "ホイールでズーム、ドラッグで移動、アイコンをクリックで詳細、ダブルクリックでチェック。",
  "初期状態で非表示の追加項目: ベンチ、ロザリオ、殻の欠片など。"],
 mod_h="ゲーム内MOD",
 mod=["[BepInEx 5](https://github.com/BepInEx/BepInEx/releases)（x64）をゲームフォルダに入れ、一度ゲームを起動します。",
  "[Releases]({rel}) から `Silksong100Map.zip` をダウンロードし、`BepInEx/plugins/Silksong100Map/` に展開します。",
  "インベントリの地図を開きます。"],
 auto="入手済みのものは自動で隠れます。MODはセーブデータ（部屋のフラグ、ノミ、能力、地図、ツール、紋章、遺物、形見）を読みます。F9パネルはゲームの言語に従います。",
 keys="- **F6**: Modのマーカーをすべて表示/非表示にします。\n- **F7**: 100%に不要な追加項目も表示します：ベンチ、ロザリーの隠し場所、殻の破片、鐘の道の駅、シャクラ（地図売り）、クエストアイテム。もう一度押すと非表示になります。\n- **F8**: 表示中のマーカーの診断を`Player.log`に書き出します。不具合の報告にのみ使います。\n- **F9**: 今いるエリアでまだ足りないものと入手方法のパネルを開きます。もう一度押すと閉じます。 その下には進行中の願いがヒントと報酬つきで表示され、必要なアイテムも進行中は地図に表示されます。\n- **F10**: まだ発見していない部屋の未入手も表示します（通常は部屋が地図に載ると表示されます）。入手済みのものは表示されません。ゲームを起動するたびにオフに戻ります。",
 lim_h="既知の制限",
 lims=["クエスト・ボス・会話で入手し、部屋に物体がないアイテムは地図に載りません（購入品は「{shops}」タブにあります）。",
  "各アイテムの入手方法は [hollowknight.wiki](https://hollowknight.wiki) を要約したものです。追加のヒント（部屋のボス、アリーナ、檻、条件）はゲームデータから生成しています。",
  "ゲームの地図に描かれない部屋は、推定サイズの破線の枠で表示します。",
  "ベンチ、ロザリーの隠し場所、シャクラは入手判定ができないため、F7がオンのときは常に表示されます。",
  "ゲーム由来でないテキスト（UI、ヒント、条件）は独自の翻訳です。"],
 fb_h="フィードバック",
 fb="場所の間違い、抜け、アイデアがあれば [Issue を作成]({iss}) してください（ケースごとにフォームがあります）。",
 dev_h="開発者向け",
 dev="すべてインストール済みのゲームから取得します。`tools/` のスクリプト（Python、UnityPy）でデータを再生成できるので、パッチやDLCの新アイテム・新エリアも再実行で追加できます。",
 cols=["フォルダ", "内容"],
 rows=["インタラクティブマップ（HTMLとJS、依存なし）。アプリとしてインストール可能。",
  "`items.json`（{n}か所）、`rooms.json`、`map.json`、`shops.json`、`i18n/`（11言語）。",
  "`map.webp`（ゲームの地図）と `icons/`。",
  "BepInEx 5 プラグイン。`powershell -File mod/build.ps1` で .NET Framework の `csc.exe` を使ってビルド（SDK不要）。",
  "ゲームファイルを読むスクリプト。`readme.py` がこれらの README を書き出します。"],
 local="ローカルで動かすには、リポジトリのルートで `python -m http.server` を実行し `http://localhost:8000/web/` を開きます。",
 regen="データの再生成:",
 sup_h="支援",
 sup="マップとMODは無料・広告なしです。100%達成の役に立ち、お礼をしたいと思ったら [Ko-fi でコーヒーをおごって]({kofi}) いただけると嬉しいです。ありがとうございます！"),
"KO": dict(
 tag="Hollow Knight: Silksong 인터랙티브 지도, 100% 공략 가이드, 게임 내 모드.",
 tag2="게임 자체 지도 위에 모든 수집품을 게임 아이콘과 획득 방법과 함께 표시합니다. 게임과 같은 11개 언어 지원.",
 nav=["인터랙티브 지도", "모드 다운로드", "잘못된 항목 신고", "후원"],
 high="주요 기능",
 bullets=["**100%에 필요한 모든 수집품:** {cats}.",
  "**게임의 지도와 아이콘:** 모든 방을 게임과 똑같이 그리고, 각 아이템에 게임 아이콘을 표시합니다. 위치는 위키가 아닌 게임 파일에서 읽었습니다.",
  "**획득 방법:** 보스, 투기장, 우리, 필요한 능력, 3막 전용 아이템 등 조건. 그리고 '{shops}' 탭에서 상인별 판매 품목과 가격을 볼 수 있습니다.",
  "**모든 소원(사이드 퀘스트)**을 {wishes} 탭에: 의뢰인, 막과 조건, 필요한 것의 위치, 보상.",
  "**게임과 같은 11개 언어**, 아이템·지역·캐릭터는 공식 명칭.",
  "**진행도 저장** (브라우저, 내보내기/가져오기 지원). 앱으로 설치 가능, 오프라인 동작.",
  "**게임 내 모드 (BepInEx 5):** Silksong 지도에 같은 아이콘 표시, 획득한 항목은 세이브를 읽어 자동으로 숨김, **F9**로 현재 지역에서 남은 항목 목록 표시."],
 fan="팬이 만든 비공식 프로젝트로, Team Cherry와 관련이 없으며 승인받지 않았습니다. 지도 그림, 아이콘, 게임 텍스트는 (c) Team Cherry입니다. [LICENSE]({r}LICENSE)와 [NOTICE.md]({r}NOTICE.md) 참고.",
 web_h="웹 지도",
 web=["[{web}]({web})에서 열고 왼쪽 위에서 언어를 고르세요.",
  "휠로 확대/축소, 드래그로 이동, 아이콘 클릭으로 상세 정보, 더블클릭으로 체크.",
  "기본적으로 숨겨진 추가 항목: 벤치, 묵주, 껍데기 파편 등."],
 mod_h="게임 내 모드",
 mod=["게임 폴더에 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases) (x64)를 설치하고 게임을 한 번 실행합니다.",
  "[Releases]({rel})에서 `Silksong100Map.zip`을 받아 `BepInEx/plugins/Silksong100Map/`에 압축을 풉니다.",
  "인벤토리의 지도를 엽니다."],
 auto="이미 가진 것은 자동으로 숨겨집니다. 모드가 세이브(방 플래그, 벼룩, 능력, 지도, 도구, 문장, 유물, 기념품)를 읽습니다. F9 패널은 게임 언어를 따릅니다.",
 keys="- **F6**: 모드의 모든 마커를 표시하거나 숨깁니다.\n- **F7**: 100%에 필요 없는 추가 항목도 표시합니다: 벤치, 묵주 보관함, 껍질 조각, 종의 길 역, 샤크라(지도 판매상), 퀘스트 아이템. 다시 누르면 숨깁니다.\n- **F8**: 보이는 마커에 대한 진단을 `Player.log`에 기록합니다. 버그를 신고할 때만 필요합니다.\n- **F9**: 현재 지역에서 아직 부족한 것과 얻는 방법을 보여 주는 패널을 엽니다. 다시 누르면 닫힙니다. 그 아래에는 진행 중인 소원이 팁과 보상과 함께 표시되며, 진행 중에는 필요한 아이템도 지도에 표시됩니다.\n- **F10**: 아직 발견하지 않은 방에서 부족한 것도 표시합니다(보통은 방이 지도에 나타나야 표시됩니다). 이미 가진 것은 절대 표시되지 않습니다. 게임을 시작할 때마다 꺼집니다.",
 lim_h="알려진 제한",
 lims=["퀘스트, 보스, 대화로 얻고 방에 물체가 없는 아이템은 지도에 없습니다 (구매품은 '{shops}' 탭에 있습니다).",
  "각 아이템의 획득 방법은 [hollowknight.wiki](https://hollowknight.wiki)를 요약한 것이며, 추가 힌트(방의 보스, 투기장, 우리, 조건)는 게임 데이터에서 가져왔습니다.",
  "게임 지도가 그리지 않는 방은 추정 크기의 점선 윤곽으로 표시됩니다.",
  "벤치, 묵주 보관함, 샤크라는 획득 여부를 알 수 없어 F7이 켜져 있으면 항상 표시됩니다.",
  "게임에서 가져오지 않은 텍스트(인터페이스, 힌트, 조건)는 자체 번역입니다."],
 fb_h="피드백",
 fb="잘못된 위치, 빠진 항목, 아이디어가 있나요? [이슈를 열어 주세요]({iss}) (경우별 양식이 있습니다).",
 dev_h="개발자용",
 dev="모든 데이터는 설치된 게임에서 나옵니다. `tools/`의 스크립트(Python, UnityPy)로 데이터를 다시 만들 수 있어, 패치나 DLC의 새 아이템과 지역도 다시 실행하면 추가됩니다.",
 cols=["폴더", "내용"],
 rows=["인터랙티브 지도 (HTML과 JS, 의존성 없음), 앱으로 설치 가능.",
  "`items.json` ({n}곳), `rooms.json`, `map.json`, `shops.json`, `i18n/` (11개 언어).",
  "`map.webp` (게임 지도)와 `icons/`.",
  "BepInEx 5 플러그인: `powershell -File mod/build.ps1`이 .NET Framework의 `csc.exe`로 빌드합니다 (SDK 불필요).",
  "게임 파일을 읽는 스크립트. `readme.py`가 이 README들을 씁니다."],
 local="로컬에서 웹 실행: 저장소 루트에서 `python -m http.server` 후 `http://localhost:8000/web/`을 엽니다.",
 regen="데이터 다시 만들기:",
 sup_h="후원",
 sup="지도와 모드는 무료이며 광고가 없습니다. 100% 달성에 도움이 되었고 감사를 전하고 싶다면 [Ko-fi에서 커피 한 잔]({kofi}) 사 주세요. 고맙습니다!"),
"ZH": dict(
 tag="空洞骑士：丝之歌 互动地图、100% 完成指南与游戏内模组。",
 tag2="在游戏自己的地图上标出所有收集品，附游戏图标和获取方法，支持游戏的全部 11 种语言。",
 nav=["互动地图", "下载模组", "报告错误物品", "捐助"],
 high="主要功能",
 bullets=["**100% 所需的全部收集品：**{cats}。",
  "**游戏自己的地图和图标：**每个房间都按游戏绘制，每个物品配有游戏图标。位置读取自游戏文件，而非抄自维基。",
  "**获取方法：**首领、竞技场或笼子、所需能力、仅第三幕的物品及其他条件；另有“{shops}”标签页列出每个商人的商品和价格。",
  "**所有愿望（支线任务）**都在“{wishes}”标签页：委托人、章节与前提、所需物品的位置和奖励。",
  "**支持游戏的 11 种语言**，物品、区域和角色均为官方名称。",
  "**保存进度**（浏览器内，可导出和导入）。可作为应用安装，离线可用。",
  "**游戏内模组（BepInEx 5）：**在丝之歌的地图上显示相同的图标，根据存档自动隐藏已收集的物品，按 **F9** 列出当前区域还缺什么。"],
 fan="粉丝制作，与 Team Cherry 无关，也未获其认可。地图美术、图标和游戏文本版权归 Team Cherry 所有；见 [LICENSE]({r}LICENSE) 和 [NOTICE.md]({r}NOTICE.md)。",
 web_h="网页地图",
 web=["打开 [{web}]({web})，在左上角选择语言。",
  "滚轮缩放，拖动移动，点击图标查看详情，双击标记为已收集。",
  "默认隐藏的额外内容：长椅、念珠、甲壳碎片等。"],
 mod_h="游戏内模组",
 mod=["在游戏文件夹中安装 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases)（x64），并启动一次游戏。",
  "从 [Releases]({rel}) 下载 `Silksong100Map.zip`，解压到 `BepInEx/plugins/Silksong100Map/`。",
  "打开物品栏中的地图。"],
 auto="已拥有的物品会自动隐藏：模组读取你的存档（房间标记、跳蚤、能力、地图、工具、纹章、遗物和纪念品）。F9 面板使用游戏的语言。",
 keys="- **F6**: 显示或隐藏模组的所有标记。\n- **F7**: 同时显示 100% 不需要的额外内容：长椅、念珠藏匿处、甲壳碎片、钟道车站、沙克拉（地图商人）和任务物品。再按一次即可隐藏。\n- **F8**: 将当前可见标记的诊断信息写入 `Player.log`。仅在报告错误时有用。\n- **F9**: 打开面板，列出你所在区域还缺的东西及获取方法。再按一次即可关闭。 下方列出进行中的愿望，附提示和奖励；进行中时，所需物品也会显示在地图上。\n- **F10**: 同时显示尚未发现的房间里缺的东西（通常房间出现在地图上后才显示）。已拥有的东西永远不会显示。每次启动游戏都会关闭。",
 lim_h="已知限制",
 lims=["通过任务、首领或对话获得、房间内没有实体的物品不在地图上（购买的物品在“{shops}”标签页中）。",
  "每件物品的获取方法摘自 [hollowknight.wiki](https://hollowknight.wiki)；额外提示（房间首领、竞技场、笼子、条件）来自游戏数据。",
  "游戏地图未绘制的房间以估计大小的虚线轮廓显示。",
  "长椅、念珠藏匿处和沙克拉无法判断是否已收集，开启 F7 时始终显示。",
  "非来自游戏的文本（界面、提示和条件）为本项目自行翻译。"],
 fb_h="反馈",
 fb="物品位置错误、缺失，或有想法？请 [提交 issue]({iss})（每种情况都有表单）。",
 dev_h="开发者",
 dev="所有数据均来自已安装的游戏：`tools/` 中的脚本（Python、UnityPy）可重新生成数据，因此补丁或 DLC 的新物品和新区域重新运行即可加入。",
 cols=["文件夹", "内容"],
 rows=["互动地图（HTML 和 JS，无依赖），可作为应用安装。",
  "`items.json`（{n} 处）、`rooms.json`、`map.json`、`shops.json` 和 `i18n/`（11 种语言）。",
  "`map.webp`（游戏地图）和 `icons/`。",
  "BepInEx 5 插件：`powershell -File mod/build.ps1` 使用 .NET Framework 的 `csc.exe` 构建（无需 SDK）。",
  "读取游戏文件的脚本；`readme.py` 生成这些 README。"],
 local="本地运行网页：在仓库根目录执行 `python -m http.server`，然后打开 `http://localhost:8000/web/`。",
 regen="重新生成数据：",
 sup_h="支持",
 sup="地图和模组免费且无广告。如果它们帮你达成了 100%，想感谢这份工作，可以 [在 Ko-fi 请我喝杯咖啡]({kofi})。谢谢！"),
"ZH_TW": dict(
 tag="空洞騎士：絲之歌 互動地圖、100% 完成指南與遊戲內模組。",
 tag2="在遊戲自己的地圖上標出所有收集品，附遊戲圖示和取得方法，支援遊戲的全部 11 種語言。",
 nav=["互動地圖", "下載模組", "回報錯誤物品", "贊助"],
 high="主要功能",
 bullets=["**100% 所需的全部收集品：**{cats}。",
  "**遊戲自己的地圖和圖示：**每個房間都依遊戲繪製，每個物品配有遊戲圖示。位置讀取自遊戲檔案，而非抄自維基。",
  "**取得方法：**頭目、競技場或籠子、所需能力、僅第三幕的物品及其他條件；另有「{shops}」分頁列出每位商人的商品和價格。",
  "**所有願望（支線任務）**都在「{wishes}」分頁：委託人、章節與前提、所需物品的位置和獎勵。",
  "**支援遊戲的 11 種語言**，物品、區域和角色皆為官方名稱。",
  "**儲存進度**（瀏覽器內，可匯出和匯入）。可安裝為應用程式，離線可用。",
  "**遊戲內模組（BepInEx 5）：**在絲之歌的地圖上顯示相同的圖示，依存檔自動隱藏已收集的物品，按 **F9** 列出目前區域還缺什麼。"],
 fan="粉絲製作，與 Team Cherry 無關，也未獲其認可。地圖美術、圖示和遊戲文字版權屬於 Team Cherry；見 [LICENSE]({r}LICENSE) 和 [NOTICE.md]({r}NOTICE.md)。",
 web_h="網頁地圖",
 web=["開啟 [{web}]({web})，在左上角選擇語言。",
  "滾輪縮放，拖曳移動，點擊圖示查看詳情，雙擊標記為已收集。",
  "預設隱藏的額外內容：長椅、念珠、甲殼碎片等。"],
 mod_h="遊戲內模組",
 mod=["在遊戲資料夾中安裝 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases)（x64），並啟動一次遊戲。",
  "從 [Releases]({rel}) 下載 `Silksong100Map.zip`，解壓縮到 `BepInEx/plugins/Silksong100Map/`。",
  "開啟物品欄中的地圖。"],
 auto="已擁有的物品會自動隱藏：模組讀取你的存檔（房間標記、跳蚤、能力、地圖、工具、紋章、遺物和紀念品）。F9 面板使用遊戲的語言。",
 keys="- **F6**: 顯示或隱藏模組的所有標記。\n- **F7**: 同時顯示 100% 不需要的額外內容：長椅、念珠藏匿處、甲殼碎片、鐘道車站、沙克拉（地圖商人）和任務物品。再按一次即可隱藏。\n- **F8**: 將目前可見標記的診斷資訊寫入 `Player.log`。僅在回報錯誤時有用。\n- **F9**: 開啟面板，列出你所在區域還缺的東西及取得方法。再按一次即可關閉。 下方列出進行中的願望，附提示和獎勵；進行中時，所需物品也會顯示在地圖上。\n- **F10**: 同時顯示尚未發現的房間裡缺的東西（通常房間出現在地圖上後才顯示）。已擁有的東西永遠不會顯示。每次啟動遊戲都會關閉。",
 lim_h="已知限制",
 lims=["透過任務、頭目或對話取得、房間內沒有實體的物品不在地圖上（購買的物品在「{shops}」分頁中）。",
  "每件物品的取得方法摘自 [hollowknight.wiki](https://hollowknight.wiki)；額外提示（房間頭目、競技場、籠子、條件）來自遊戲資料。",
  "遊戲地圖未繪製的房間以估計大小的虛線輪廓顯示。",
  "長椅、念珠藏匿處和沙克拉無法判斷是否已收集，開啟 F7 時始終顯示。",
  "非來自遊戲的文字（介面、提示和條件）為本專案自行翻譯。"],
 fb_h="意見回饋",
 fb="物品位置錯誤、缺漏，或有想法？請 [提交 issue]({iss})（每種情況都有表單）。",
 dev_h="開發者",
 dev="所有資料都來自已安裝的遊戲：`tools/` 中的腳本（Python、UnityPy）可重新產生資料，因此更新或 DLC 的新物品和新區域重新執行即可加入。",
 cols=["資料夾", "內容"],
 rows=["互動地圖（HTML 和 JS，無相依套件），可安裝為應用程式。",
  "`items.json`（{n} 處）、`rooms.json`、`map.json`、`shops.json` 和 `i18n/`（11 種語言）。",
  "`map.webp`（遊戲地圖）和 `icons/`。",
  "BepInEx 5 外掛：`powershell -File mod/build.ps1` 使用 .NET Framework 的 `csc.exe` 建置（不需 SDK）。",
  "讀取遊戲檔案的腳本；`readme.py` 產生這些 README。"],
 local="在本機執行網頁：在儲存庫根目錄執行 `python -m http.server`，然後開啟 `http://localhost:8000/web/`。",
 regen="重新產生資料：",
 sup_h="支持",
 sup="地圖和模組免費且無廣告。如果它們幫你達成了 100%，想感謝這份工作，可以 [在 Ko-fi 請我喝杯咖啡]({kofi})。謝謝！"),
}
# Fishing (DLC): one more highlight, after the wishes
FISH = {"EN": "**Fishing (Sea of Sorrow):** every spot where the Linecaster catches reelbugs, with the chance of each one and the lure it needs. In the mod they show once you have the Linecaster and hide once you have caught everything there.",
        "ES": "**Pesca (Sea of Sorrow):** cada sitio donde el Lanzasedales captura bichos, con la probabilidad de cada uno y el señuelo que pide. En el mod salen cuando tienes el Lanzasedales y desaparecen cuando has capturado todo lo de ese sitio.",
        "FR": "**Pêche (Sea of Sorrow) :** chaque endroit où la canne attrape des insectes, avec la probabilité de chacun et le leurre requis. Dans le mod, ils apparaissent une fois la canne obtenue et disparaissent quand tout y a été attrapé.",
        "DE": "**Angeln (Sea of Sorrow):** jede Stelle, an der man mit der Angel Insekten fängt, mit der Chance für jedes und dem nötigen Köder. Im Mod erscheinen sie, sobald du die Angel hast, und verschwinden, wenn dort alles gefangen ist.",
        "IT": "**Pesca (Sea of Sorrow):** ogni punto in cui la lenza cattura insetti, con la probabilità di ciascuno e l'esca richiesta. Nella mod compaiono quando hai la lenza e spariscono quando hai catturato tutto lì.",
        "PT": "**Pesca (Sea of Sorrow):** cada ponto onde a linha captura insetos, com a chance de cada um e a isca necessária. No mod eles aparecem quando você tem a linha e somem quando você capturou tudo ali.",
        "RU": "**Рыбалка (Sea of Sorrow):** все места, где удочкой ловятся жуки, с шансом каждого и нужной приманкой. В моде они появляются, когда у вас есть удочка, и исчезают, когда там всё поймано.",
        "JA": "**釣り (Sea of Sorrow):** 釣り竿で虫が釣れる場所すべてと、それぞれの確率と必要なルアー。Modでは釣り竿を手に入れると表示され、その場所の虫をすべて釣ると消えます。",
        "KO": "**낚시 (Sea of Sorrow):** 낚싯대로 벌레를 잡을 수 있는 모든 장소와 각 벌레의 확률, 필요한 미끼. 모드에서는 낚싯대를 얻으면 표시되고, 그곳의 벌레를 모두 잡으면 사라집니다.",
        "ZH": "**钓鱼（Sea of Sorrow）：** 每个可以用钓竿钓到虫子的地点，以及每种虫子的概率和所需的鱼饵。在模组中，获得钓竿后显示，钓完该处所有虫子后消失。",
        "ZH_TW": "**釣魚（Sea of Sorrow）：** 每個可以用釣竿釣到蟲子的地點，以及每種蟲子的機率和所需的魚餌。在模組中，獲得釣竿後顯示，釣完該處所有蟲子後消失。"}
for l, b in FISH.items(): T[l]["bullets"].insert(4, b)
# F11 (only what counts for the completion %): appended to each language's key list
F11 = {"EN": "- **F11**: show only what counts for the game's completion % (107% with Sea of Sorrow) or is needed to get it (fleas, craftmetal, keys...). Without it, the F9 panel tags the rest. A dotted line on the map leads you to the nearest of those you can already get.",
       "ES": "- **F11**: muestra solo lo que cuenta para el porcentaje del juego (107% con Sea of Sorrow) o hace falta para conseguirlo (pulgas, metal, llaves...). Sin él, el panel F9 marca el resto. Una línea de puntos en el mapa te lleva al más cercano que ya puedes conseguir.",
       "FR": "- **F11** : n'affiche que ce qui compte pour le pourcentage du jeu (107 % avec Sea of Sorrow) ou sert à l'obtenir (puces, métal, clés...). Sinon, le panneau F9 signale le reste. Une ligne pointillée sur la carte vous mène au plus proche que vous pouvez déjà obtenir.",
       "DE": "- **F11**: zeigt nur, was für den Spielfortschritt in % zählt (107 % mit Sea of Sorrow) oder dafür nötig ist (Flöhe, Metall, Schlüssel...). Ohne F11 markiert das F9-Fenster den Rest. Eine gepunktete Linie auf der Karte führt dich zum nächsten, das du schon bekommen kannst.",
       "IT": "- **F11**: mostra solo ciò che conta per la percentuale del gioco (107% con Sea of Sorrow) o serve per ottenerlo (pulci, metallo, chiavi...). Altrimenti il pannello F9 segnala il resto. Una linea tratteggiata sulla mappa ti porta al più vicino che puoi già ottenere.",
       "PT": "- **F11**: mostra só o que conta para a porcentagem do jogo (107% com Sea of Sorrow) ou é necessário para obtê-lo (pulgas, metal, chaves...). Sem ele, o painel F9 marca o resto. Uma linha pontilhada no mapa leva você ao mais próximo que já pode obter.",
       "RU": "- **F11**: показывать только то, что идёт в процент прохождения (107% с Sea of Sorrow) или нужно, чтобы это получить (блохи, металл, ключи...). Без него панель F9 помечает остальное. Пунктир на карте ведёт к ближайшему из них, который уже можно получить.",
       "JA": "- **F11**: ゲームの達成率に含まれるもの（Sea of Sorrow込みで107%）と、その入手に必要なもの（ノミ、金属、鍵など）だけを表示します。オフのときは、F9パネルが残りに印を付けます。 マップ上の点線が、今すでに取れる最寄りのものへ案内します。",
       "KO": "- **F11**: 게임 달성률에 포함되는 것(Sea of Sorrow 포함 107%)과 그것을 얻는 데 필요한 것(벼룩, 금속, 열쇠 등)만 표시합니다. 끄면 F9 패널이 나머지를 표시합니다. 지도의 점선이 지금 얻을 수 있는 가장 가까운 것으로 안내합니다.",
       "ZH": "- **F11**：只显示计入游戏完成度的内容（含 Sea of Sorrow 为 107%）以及获得它们所需的东西（跳蚤、金属、钥匙等）。关闭时，F9 面板会标出其余内容。 地图上的虚线会带你前往目前已能获得的最近一个。",
       "ZH_TW": "- **F11**：只顯示計入遊戲完成度的內容（含 Sea of Sorrow 為 107%）以及獲得它們所需的東西（跳蚤、金屬、鑰匙等）。關閉時，F9 面板會標出其餘內容。 地圖上的虛線會帶你前往目前已能獲得的最近一個。"}
for l, k in F11.items(): T[l]["keys"] += "\n" + k

REGEN = """```powershell
pip install UnityPy TypeTreeGeneratorAPI Pillow cryptography
cd tools
python index_assets.py; python extract.py; python mapx.py; python lockscan.py; python fishing.py; python transitions.py; python special_links.py
python build_data.py .; python shops.py .; python quests.py .
python mapimg.py; python icons.py; python i18n.py .; python ogimage.py; python readme.py
```"""


def page(lang):
    t, ui = T[lang], UI[lang]
    r = "" if lang == "EN" else "../"
    sep = "、" if lang in ("JA", "ZH", "ZH_TW") else ", "
    f = dict(n=len(json.load(open(os.path.join(ROOT, "web", "data", "items.json"), encoding="utf-8"))), cats=sep.join(ui["cat." + c] for c in CATS), shops=ui["tabShops"], wishes=ui["tabWishes"], web=WEB, rel=REL, iss=ISS, kofi=KOFI, r=r)
    fmt = lambda s: s.format(**f)
    bar = " ·\n  ".join(f"<b>{UI[l]['langName']}</b>" if l == lang else f'<a href="{r}{FILES[l]}">{UI[l]["langName"]}</a>' for l in FILES)
    nav = t["nav"]
    folders = ["web/", "web/data/", "web/img/", "mod/", "tools/"]
    out = f'''<!-- Written by tools/readme.py: edit there, not here. -->
<p align="center">
  <img src="{r}web/icon.svg" width="96" height="96" alt="Silksong 107% Map + Sea of Sorrow DLC">
</p>

<h1 align="center">Silksong 107% Map + Sea of Sorrow DLC</h1>

<p align="center">
  <b>{t["tag"]}</b><br>
  {t["tag2"]}
</p>

<p align="center">
  <a href="{WEB}"><img src="https://img.shields.io/badge/web-map-c9a46b?style=flat-square" alt="{nav[0]}"></a>
  <a href="{REL}"><img src="https://img.shields.io/github/v/release/mrtinotano/SilksongCompletionMap?style=flat-square&label=mod&color=c9a46b" alt="mod"></a>
  <a href="{REPO}/releases"><img src="https://img.shields.io/github/downloads/mrtinotano/SilksongCompletionMap/total?style=flat-square&color=4a4a4a" alt="downloads"></a>
  <img src="https://img.shields.io/badge/languages-11-4a4a4a?style=flat-square" alt="11">
  <a href="{r}LICENSE"><img src="https://img.shields.io/github/license/mrtinotano/SilksongCompletionMap?style=flat-square&color=4a4a4a" alt="MIT"></a>
  <a href="{KOFI}"><img src="https://img.shields.io/badge/Ko--fi-support-FF5E5B?style=flat-square&logo=ko-fi&logoColor=white" alt="Ko-fi"></a>
</p>

<p align="center">
  {bar}
</p>

<p align="center">
  <a href="{WEB}?lang={lang.lower()}"><b>{nav[0]}</b></a> ·
  <a href="{REL}"><b>{nav[1]}</b></a> ·
  <a href="{ISS}">{nav[2]}</a> ·
  <a href="{KOFI}">{nav[3]}</a>
</p>

<p align="center">
  <a href="{WEB}?lang={lang.lower()}"><img src="{r}web/img/og.png" width="860" alt="{ui["title"]}"></a>
</p>

## {t["high"]}
''' + "\n".join("- " + fmt(b) for b in t["bullets"]) + f'''

{fmt(t["fan"])}

## {t["web_h"]}
''' + "\n".join("- " + fmt(b) for b in t["web"]) + f'''

## {t["mod_h"]}
''' + "\n".join(f"{i}. " + fmt(b) for i, b in enumerate(t["mod"], 1)) + f'''

{t["auto"]}

{t["keys"]}

<p align="center">
  <img src="{r}web/img/mod/map.jpg" width="49%" alt="F6"> <img src="{r}web/img/mod/panel.jpg" width="49%" alt="F9">
  <img src="{r}web/img/mod/shops.jpg" width="49%" alt="F9"> <img src="{r}web/img/mod/wishes.jpg" width="49%" alt="F9">
</p>

## {t["lim_h"]}
''' + "\n".join("- " + fmt(b) for b in t["lims"]) + f'''

## {t["fb_h"]}
{fmt(t["fb"])}

## {t["dev_h"]}
{t["dev"]}

| {t["cols"][0]} | {t["cols"][1]} |
|---|---|
''' + "\n".join(f"| `{d}` | {fmt(row)} |" for d, row in zip(folders, t["rows"])) + f'''

{t["local"]}

{t["regen"]}
{REGEN}

## {t["sup_h"]}
{fmt(t["sup"])}

<a href="{KOFI}"><img src="https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Ko-fi"></a>
'''
    if lang == "EN":
        out += "\n<sub>Keywords: Silksong map, Silksong 100%, Silksong guide, Silksong interactive map, Silksong collectibles, " \
               "mask shards, spool fragments, lost fleas, crests, tools, relics, Silksong DLC, Silksong mod.</sub>\n"
    return out


if __name__ == "__main__":
    assert set(T) == set(FILES) == set(UI), "one README per game language"
    for lang, path in FILES.items():
        assert all(len(T[lang][k]) == len(T["EN"][k]) for k in T["EN"] if isinstance(T["EN"][k], list)), lang
        p = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(page(lang))
    print("ok", len(FILES))

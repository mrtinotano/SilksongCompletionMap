// Silksong 107% In-Game Map — BepInEx 5 plugin.
// Draws every 100% collectible you still lack on the in-game map, with the item's own icon, once its room is on your map.
// F6: show / hide markers. F7: extras (benches, rosaries...). F8: log diagnostics. F9: pending list for your area and wishes in progress, with hints.
// F10: also show what you lack in rooms not on your map yet. Objectives of wishes in progress show on the map too.
// F11: only what counts for the game's completion % (107% with Sea of Sorrow); the F9 panel tags what does not count.
// With F11 on, a dotted line on the map leads from where you are to the nearest pending item you can already reach.
// Fishing spots show once you have the Linecaster, until you have caught every reelbug they give.
// The keys can be changed in BepInEx/config/mrtinotano.silksong100map.cfg.
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using BepInEx;
using HarmonyLib;
using UnityEngine;

[BepInPlugin("mrtinotano.silksong100map", "Silksong 107% In-Game Map", "2.0.4")]
public class Silksong100Map : BaseUnityPlugin
{
    class Item
    {
        public string cat, name, keyScene, keyId, pd, icon, check, hint, area, id, room;
        public int idx;
        public bool counts;  // counts for the game's completion %
        public string need;
        public string[] req;  // raw conditions: abilities ("hasX", "room:hasX"), "blackThreadWorld" (Act 3), "!x" = before x
        public string scene;  // lower case  // does not count, but is needed for something that does: shown and untagged like what counts
        public Vector2 pos;
        public string[][] fish;  // fishing spot: reelbug item, % chance, lure needed (1 lava, 2 lifeblood, 0 none)
        public GameObject marker;
    }

    class Wish { public int n; public string[] steps; public int[] items; }

    static readonly Dictionary<string, Color> Colors = new Dictionary<string, Color> {
        {"mask", Hex(0xff5d73)}, {"spool", Hex(0xf0e6ff)}, {"flea", Hex(0xffb347)}, {"tool", Hex(0x4fc3f7)},
        {"crest", Hex(0xc792ea)}, {"ability", Hex(0xffd54f)}, {"melody", Hex(0x7fdbff)}, {"silkheart", Hex(0xe53935)}, {"locket", Hex(0x80cbc4)},
        {"relic", Hex(0xa1887f)}, {"memento", Hex(0xf48fb1)}, {"map", Hex(0xaed581)}, {"craftmetal", Hex(0x90a4ae)},
        {"paleoil", Hex(0xfff59d)}, {"key", Hex(0xffcc80)}, {"gate", Hex(0x26c6da)}, {"lock", Hex(0xffd740)}, {"fish", Hex(0x4db6ac)},
    };
    // gate ring colour by ability, so the Clawline, Needolin and Drifter's Cloak (similar icons) tell apart
    static readonly Dictionary<string, Color> GateColors = new Dictionary<string, Color> {
        {"hasHarpoonDash", Hex(0x26c6da)}, {"hasNeedolin", Hex(0xff7043)}, {"hasBrolly", Hex(0xb388ff)}, {"hasWalljump", Hex(0x9ccc65)}, {"hasDoubleJump", Hex(0xf48fb1)}, {"hasSuperJump", Hex(0x448aff)},
    };
    // Categories hidden unless F7 is pressed (not needed for 100%).
    static readonly HashSet<string> Extra = new HashSet<string> { "bench", "rosary", "shards", "bellway", "mapper", "misc" };
    const float DotSize = 0.35f, IconSize = 0.5f;

    readonly List<Item> items = new List<Item>();
    readonly Dictionary<string, string> roomArea = new Dictionary<string, string>();
    // texts.tsv: "<LANG>\t<key>" -> text, in every language the game has (names from the game's own localisation).
    readonly Dictionary<string, string> texts = new Dictionary<string, string>();
    GUIStyle style, panel;
    Dictionary<string, SavedItem> savedItems;
    GameMap map;
    GameObject root;
    bool show = true, showExtra, showList, showUnmapped, only107;
    // buyable 100% items: zones, category, save bool set on purchase, tools to check when there is none
    class Buy { public int n; public string pd, cat; public string[] areas, tools, need; }
    readonly List<Buy> buys = new List<Buy>();
    readonly List<Wish> wishes = new List<Wish>(), active = new List<Wish>();
    readonly HashSet<int> wishItems = new HashSet<int>(), activeItems = new HashSet<int>();
    HashSet<string> visited;  // PlayerData.scenesVisited, refreshed with mapped
    HashSet<string> mapped;  // rooms on the player's map (PlayerData.scenesMapped), refreshed with the markers
    float nextSearch, nextRefresh;
    Vector3 lastScale; bool zoomed;
    float percent = -1;  // the game's own completion %, as on the save file screen
    Vector2 scroll;

    KeyCode kShow, kExtra, kDiag, kList, kUnmapped, kOnly107;

    void Awake()
    {
        kShow = Config.Bind("Keys", "ShowMarkers", KeyCode.F6, "Show / hide the markers").Value;
        kExtra = Config.Bind("Keys", "ShowExtras", KeyCode.F7, "Also show benches, rosaries and other extras").Value;
        kDiag = Config.Bind("Keys", "Diagnostics", KeyCode.F8, "Write a diagnostic to Player.log").Value;
        kList = Config.Bind("Keys", "PendingList", KeyCode.F9, "Open / close the panel with what you lack").Value;
        kUnmapped = Config.Bind("Keys", "ShowUnmapped", KeyCode.F10, "Also show what you lack in rooms not on your map yet").Value;
        kOnly107 = Config.Bind("Keys", "Only107", KeyCode.F11, "Show only what counts for the game's completion %").Value;
        // The save slots show the completion % only once Farsight is built in Bellhart (SaveStats.UnlockedCompletionRate):
        // show it always (the mod recounts it while you play, so the saved value is current).
        try
        {
            new Harmony("mrtinotano.silksong100map").Patch(typeof(SaveStats).GetConstructor(new[] { typeof(PlayerData), typeof(SaveGameData) }),
                postfix: new HarmonyMethod(typeof(Silksong100Map).GetMethod("ShowPercent", BindingFlags.Static | BindingFlags.NonPublic)));
        }
        catch (System.Exception e) { Debug.Log("[Silksong100Map] save slot % patch failed: " + e.Message); }
        string path = Path.Combine(Path.GetDirectoryName(typeof(Silksong100Map).Assembly.Location), "items.tsv");
        foreach (string line in File.ReadAllLines(path))
        {
            string[] p = line.Split('\t');
            if (p.Length < 10) continue;
            items.Add(new Item {
                cat = p[0], name = p[3], keyScene = p[4], keyId = p[5], pd = p[6], icon = p[7], check = p[8], hint = p[9],
                area = p.Length > 10 ? p[10] : "", room = p.Length > 11 ? p[11] : "", counts = p.Length > 12 && p[12] == "1", need = p.Length > 12 && p[12].StartsWith("need:") ? p[12].Substring(5) : null,
                req = p.Length > 13 && p[13].Length > 0 ? p[13].Split(',') : new string[0], scene = p.Length > 14 ? p[14] : "", id = items.Count.ToString(), idx = items.Count,
                pos = new Vector2(float.Parse(p[1], CultureInfo.InvariantCulture), float.Parse(p[2], CultureInfo.InvariantCulture)),
                fish = p[8].StartsWith("fish:") ? System.Array.ConvertAll(p[8].Substring(5).Split(','), f => f.Split('=')) : null
            });
        }
        foreach (string line in File.ReadAllLines(Path.Combine(Path.GetDirectoryName(path), "areas.tsv")))
        {
            string[] p = line.Split('\t');
            if (p.Length == 2) roomArea[p[0]] = p[1];
        }
        string tsv = Path.Combine(Path.GetDirectoryName(path), "texts.tsv");
        if (File.Exists(tsv))
            foreach (string line in File.ReadAllLines(tsv))
            {
                int a = line.IndexOf('\t'), b = a < 0 ? -1 : line.IndexOf('\t', a + 1);
                if (b > 0) texts[line.Substring(0, b)] = line.Substring(b + 1);
            }
        // wishes: "*\tqs<n>" = save names of their steps, "*\tqi<n>" = items.tsv lines of their objectives
        string st, si;
        for (int n = 0; texts.TryGetValue("*\tqs" + n, out st); n++)
        {
            var w = new Wish { n = n, steps = st.Split('|'), items = new int[0] };
            if (texts.TryGetValue("*\tqi" + n, out si)) w.items = System.Array.ConvertAll(si.Split(','), int.Parse);
            wishes.Add(w); wishItems.UnionWith(w.items);
        }
        for (int n = 0; texts.TryGetValue("*\tsh" + n, out st); n++)
        {
            string[] p = st.Split('|');
            buys.Add(new Buy { n = n, areas = p[0].Split(','), cat = p[1], pd = p[2], tools = p[3].Split(','), need = p.Length > 4 && p[4].Length > 0 ? p[4].Split(',') : new string[0] });
        }
        string gpath = Path.Combine(Path.GetDirectoryName(path), "graph.tsv");
        if (File.Exists(gpath))
            foreach (string line in File.ReadAllLines(gpath))
            {
                string[] p = line.Split('\t');
                if (p[0] == "s" && p.Length == 6)
                    sceneXf[p[1]] = new[] { F(p[2]), F(p[3]), F(p[4]), F(p[5]) };
                else if (p[0] == "e" && p.Length == 5)
                {
                    List<Exit> l;
                    if (!exits.TryGetValue(p[1], out l)) exits[p[1]] = l = new List<Exit>();
                    l.Add(new Exit { to = p[2], pos = new Vector2(F(p[3]), F(p[4])) });
                }
            }
        Debug.Log("[Silksong100Map] loaded " + items.Count + " markers, " + wishes.Count + " wishes, " + texts.Count + " texts");
    }

    void Update()
    {
        if (Input.GetKeyDown(kShow)) { show = !show; if (root) root.SetActive(show); }
        if (Input.GetKeyDown(kExtra)) { showExtra = !showExtra; if (root) Destroy(root); root = null; }
        if (Input.GetKeyDown(kDiag)) Diag();
        if (Input.GetKeyDown(kList)) showList = !showList;
        // the game hides the cursor, so the panel scrolls with the wheel anywhere or PgUp / PgDn (GUI clamps the range)
        if (showList)
        {
            float page = Screen.height * 0.35f;
            scroll.y = Mathf.Max(0, scroll.y - Input.mouseScrollDelta.y * page / 4
                + (Input.GetKeyDown(KeyCode.PageDown) ? page : 0) - (Input.GetKeyDown(KeyCode.PageUp) ? page : 0));
        }
        if (Input.GetKeyDown(kUnmapped)) { showUnmapped = !showUnmapped; nextRefresh = 0; }
        if (Input.GetKeyDown(kOnly107)) { only107 = !only107; nextRefresh = 0; }

        // The map is spawned lazily by the inventory; look for it at most twice a second.
        if (map == null && Time.unscaledTime > nextSearch)
        {
            nextSearch = Time.unscaledTime + 0.5f;
            map = FindAnyObjectByType<GameMap>(FindObjectsInactive.Include);
            root = null;
        }
        if (map != null && root == null) { Build(); routeKey = null; route = null; }
        // zooming the map out and in hides the map's children, ours too: keep the markers as F6 left them,
        // and once a zoom ends switch them off and on (what pressing F6 twice did) so they draw again
        if (root != null)
        {
            Vector3 scale = map.transform.lossyScale;
            if (scale != lastScale) { lastScale = scale; zoomed = true; }
            else if (zoomed && show) { zoomed = false; root.SetActive(false); }
            if (root.activeSelf != show) root.SetActive(show);
        }
        // Save data changes while playing; refresh wishes once a second, and what is hidden while the map is visible.
        if (Time.unscaledTime > nextRefresh)
        {
            nextRefresh = Time.unscaledTime + 1f;
            LoadWishes();
            if (savedItems == null && only107) LoadSavedItems();
            if (mapped == null && only107) LoadMapped();
            UpdateRoute();
            if (PlayerData.instance != null)  // also keeps the % the game saves up to date
                try { PlayerData.instance.CountGameCompletion(); percent = PlayerData.instance.completionPercentage; } catch { }
            if (root != null && map.gameObject.activeInHierarchy)
            {
                LoadMapped();
                foreach (Item it in items)
                    if (it.marker) it.marker.SetActive(Visible(it));
            }
        }
    }

    // ---- F11 guide: breadth-first search over the room exits from the current scene to the nearest pending item that counts
    // (or is needed for what counts) and whose ability / act conditions you meet; drawn as dots from you, door by door.
    // ponytail: rooms counted as hops, not walking distance; no Bellway / Ventrica shortcuts. Add weights if routes look odd.
    class Exit { public string to; public Vector2 pos; }
    readonly Dictionary<string, float[]> sceneXf = new Dictionary<string, float[]>();  // scene -> map x0, y0, scale x, scale y
    readonly Dictionary<string, List<Exit>> exits = new Dictionary<string, List<Exit>>();
    GameObject route; string routeKey; Item target; int targetHops; Sprite routeDot, routeRing;
    static float F(string s) { return float.Parse(s, CultureInfo.InvariantCulture); }

    bool CanReach(Item it)
    {
        foreach (string r in it.req)
        {
            string c = r.StartsWith("room:") ? r.Substring(5) : r;
            if (c.StartsWith("pre:")) { if (!PdBool(c.Substring(4))) return false; }  // done somewhere else first (the Widow before Loddie's pouch)
            else if (c == "!blackThreadWorld") { if (PdBool("blackThreadWorld")) return false; }
            else if ((c.StartsWith("has") || c == "blackThreadWorld") && !PdBool(c)) return false;
        }
        return true;
    }

    string CurrentScene() { return GameManager.instance != null ? GameManager.instance.sceneName.ToLowerInvariant() : ""; }

    void UpdateRoute()
    {
        target = null;
        string start = CurrentScene();
        if (!only107 || !sceneXf.ContainsKey(start)) { DrawRoute(null, null); return; }
        var want = new Dictionary<string, List<Item>>();
        foreach (Item it in items)
            if ((it.counts || it.need != null) && it.cat != "gate" && it.cat != "lock" && !Collected(it) && CanReach(it))  // also rooms not on your map yet: the ring marks the spot
            {
                List<Item> l;
                if (!want.TryGetValue(it.scene, out l)) want[it.scene] = l = new List<Item>();
                l.Add(it);
            }
        var prev = new Dictionary<string, string> { { start, null } };
        var queue = new Queue<string>(); queue.Enqueue(start);
        string found = null;
        while (queue.Count > 0 && found == null)
        {
            string sc = queue.Dequeue();
            if (want.ContainsKey(sc)) { found = sc; break; }
            List<Exit> l;
            if (exits.TryGetValue(sc, out l))
                foreach (Exit e in l)
                    if (!prev.ContainsKey(e.to) && sceneXf.ContainsKey(e.to)) { prev[e.to] = sc; queue.Enqueue(e.to); }
        }
        if (found == null) { DrawRoute(null, null); return; }
        var path = new List<string>();
        for (string sc = found; sc != null; sc = prev[sc]) path.Insert(0, sc);
        // the hero's spot on the map
        float[] x = sceneXf[start];
        Vector3 h = HeroController.instance != null ? HeroController.instance.transform.position : Vector3.zero;
        var pts = new List<Vector2> { new Vector2(x[0] + h.x * x[2], x[1] + h.y * x[3]) };
        for (int i = 0; i + 1 < path.Count; i++)
        {
            pts.Add(Door(path[i], path[i + 1], pts[pts.Count - 1]));
            pts.Add(Door(path[i + 1], path[i], pts[pts.Count - 1]));  // the way in on the other side
        }
        target = want[found][0];
        foreach (Item it in want[found]) if ((it.pos - pts[pts.Count - 1]).sqrMagnitude < (target.pos - pts[pts.Count - 1]).sqrMagnitude) target = it;
        targetHops = path.Count - 1;
        pts.Add(target.pos);
        DrawRoute(target.idx + "|" + string.Join(">", path.ToArray()), pts);
    }

    // the exit of scene a that leads to b nearest to the last point (b's side: the exit back to a)
    Vector2 Door(string a, string b, Vector2 near)
    {
        Vector2 best = near; float d = float.MaxValue;
        List<Exit> l;
        if (exits.TryGetValue(a, out l))
            foreach (Exit e in l)
                if (e.to == b && (e.pos - near).sqrMagnitude < d) { d = (e.pos - near).sqrMagnitude; best = e.pos; }
        return best;
    }

    void DrawRoute(string key, List<Vector2> pts)
    {
        if (key == routeKey && (route != null) == (key != null)) return;
        routeKey = key;
        if (route != null) Destroy(route);
        route = null;
        if (key == null || map == null || root == null) return;
        SpriteRenderer roomSr = map.GetComponentInChildren<SpriteRenderer>(true);
        route = new GameObject("Silksong100Map Route");
        route.layer = map.gameObject.layer;
        route.transform.SetParent(root.transform, false);
        if (routeDot == null) { routeDot = MakeDot(); routeRing = MakeRing(); }
        Sprite dot = routeDot;
        Color c = new Color(1f, 0.92f, 0.45f, 0.95f);
        for (int i = 0; i + 1 < pts.Count; i++)
        {
            float len = Vector2.Distance(pts[i], pts[i + 1]);
            for (float t = 0; t < len; t += 0.22f)
            {
                GameObject d = Sprite(route.transform, "dot", dot, c, roomSr, 99);
                Vector2 p = Vector2.Lerp(pts[i], pts[i + 1], t / len);
                d.transform.localPosition = new Vector3(p.x, p.y, -0.4f);
                d.transform.localScale = Vector3.one * 0.12f;
            }
        }
        GameObject ring = Sprite(route.transform, "target", routeRing, c, roomSr, 102);
        ring.transform.localPosition = new Vector3(pts[pts.Count - 1].x, pts[pts.Count - 1].y, -0.6f);
        ring.transform.localScale = Vector3.one * DotSize * 2.6f;
    }

    // On the map only while you lack it and its room is on your map (F10: any room).
    bool Pending(Item it)
    {
        if (it.fish != null && !Owned("Linecaster")) return false;
        // gates, locks, what is needed for the % and the objectives of wishes in progress (many give what counts): kept
        if (only107 && !it.counts && it.need == null && it.cat != "gate" && it.cat != "lock" && !activeItems.Contains(it.idx)) return false;
        return !Collected(it) && (showUnmapped || string.IsNullOrEmpty(it.room) || mapped == null || mapped.Contains(it.room));
    }

    // Extras (F7) show only with F7, except the objectives of a wish in progress.
    bool Visible(Item it)
    {
        if (it.cat == "misc" && wishItems.Contains(it.idx)) return Pending(it) && activeItems.Contains(it.idx);  // a wish's objective: only while it is accepted
        return Pending(it) && (showExtra || !Extra.Contains(it.cat) || it.counts || activeItems.Contains(it.idx));
    }

    // Wishes in progress: a step accepted, the last step never completed.
    void LoadWishes()
    {
        active.Clear(); activeItems.Clear();
        PlayerData pd = PlayerData.instance;
        if (pd == null || pd.QuestCompletionData == null) return;
        foreach (Wish w in wishes)
            try
            {
                var last = pd.QuestCompletionData.GetData(w.steps[w.steps.Length - 1]);
                if (last.IsCompleted || last.WasEverCompleted)
                {
                    // the Druid buys the other 4 mossberries after his wish: all 7 give Druid's Eyes
                    if (w.steps[w.steps.Length - 1] == "Mossberry Collection 1" && !Owned("Mosscreep Tool 2")) activeItems.UnionWith(w.items);
                    continue;
                }
                foreach (string s in w.steps)
                    if (pd.QuestCompletionData.GetData(s).IsAccepted) { active.Add(w); activeItems.UnionWith(w.items); break; }
            }
            catch { }
    }

    void LoadMapped()
    {
        PlayerData pd = PlayerData.instance;
        visited = pd != null && pd.scenesVisited != null ? new HashSet<string>(pd.scenesVisited, System.StringComparer.OrdinalIgnoreCase) : null;
        mapped = pd != null && pd.scenesMapped != null ? new HashSet<string>(pd.scenesMapped, System.StringComparer.OrdinalIgnoreCase) : null;
        // a bought zone map shows all its rooms, which are not in scenesMapped until visited: ask the game
        if (mapped != null && map != null)
            foreach (Item it in items)
            {
                bool sprite;
                if (!string.IsNullOrEmpty(it.room) && !mapped.Contains(it.room))
                    try { if (map.HasMapForScene(it.room, out sprite)) mapped.Add(it.room); } catch { }
            }
    }

    void Build()
    {
        // Use the room sprites' layer/sorting so the map camera renders our markers on top of them.
        SpriteRenderer roomSr = map.GetComponentInChildren<SpriteRenderer>(true);
        root = new GameObject("Silksong100Map Markers");
        root.layer = map.gameObject.layer;
        root.transform.SetParent(map.transform, false);
        root.SetActive(show);
        Sprite dot = MakeDot(), ring = MakeRing();
        LoadSavedItems();
        LoadMapped();
        LoadWishes();

        foreach (Item it in items)
        {
            it.marker = null;
            if (!showExtra && Extra.Contains(it.cat) && !it.counts && !wishItems.Contains(it.idx)) continue;
            Color c;
            Color col = Colors.TryGetValue(it.cat, out c) ? c : Color.gray;
            // ability gates look like a hint, not a pickup: a dashed ring with a small icon of the ability inside
            bool gate = it.cat == "gate" || it.cat == "lock";  // key-locked doors: same ring, gold
            if (gate && it.pd != null && GateColors.TryGetValue(it.pd.StartsWith("bellShrine") ? "hasNeedolin" : it.pd, out c)) col = c;  // bell shrines: rung with the Needolin
            float size = gate ? DotSize * 1.6f : DotSize;
            it.marker = Sprite(root.transform, it.cat + ": " + it.name, gate ? ring : dot, col, roomSr, 100);
            it.marker.transform.localPosition = new Vector3(it.pos.x, it.pos.y, -0.5f);
            it.marker.transform.localScale = Vector3.one * size;

            Sprite icon = Icon(it);
            if (icon != null)
            {
                // Icon on top of a dimmed category disc (gates: inside the ring, smaller); its longest side is IconSize map units.
                if (!gate) it.marker.GetComponent<SpriteRenderer>().color = new Color(col.r * 0.5f, col.g * 0.5f, col.b * 0.5f, 0.9f);
                GameObject ic = Sprite(it.marker.transform, "icon", icon, new Color(1, 1, 1, gate ? 0.85f : 1f), roomSr, 101);
                float side = Mathf.Max(icon.bounds.size.x, icon.bounds.size.y);
                ic.transform.localScale = Vector3.one * ((gate ? IconSize * 0.55f : IconSize) / size / side);
                ic.transform.localPosition = new Vector3(0, 0, -0.01f);
            }
            it.marker.SetActive(Visible(it));
        }
    }

    static GameObject Sprite(Transform parent, string name, Sprite sprite, Color color, SpriteRenderer like, int order)
    {
        var go = new GameObject(name);
        go.layer = parent.gameObject.layer;
        go.transform.SetParent(parent, false);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = sprite;
        sr.color = color;
        if (like != null) { sr.sortingLayerID = like.sortingLayerID; sr.sortingOrder = like.sortingOrder + order; }
        return go;
    }

    void LoadSavedItems()
    {
        savedItems = new Dictionary<string, SavedItem>();
        foreach (SavedItem s in Resources.FindObjectsOfTypeAll<SavedItem>())
            if (s != null && !savedItems.ContainsKey(s.name)) savedItems[s.name] = s;
    }

    // The item's own sprite from the game; else the web's icon shipped in icons/ (masks, spools, fleas, shrines... have no item sprite).
    Sprite Icon(Item it)
    {
        SavedItem s;
        if (!string.IsNullOrEmpty(it.icon) && savedItems.TryGetValue(it.icon.Split('|')[0], out s))
            try { Sprite g = s.GetPopupIcon(); if (g != null) return g; } catch { }
        string img;
        return texts.TryGetValue("*\ti" + it.id, out img) ? Png(img) : null;
    }

    readonly Dictionary<string, Sprite> pngs = new Dictionary<string, Sprite>();
    Sprite Png(string name)
    {
        Sprite sp;
        if (pngs.TryGetValue(name, out sp)) return sp;
        string f = Path.Combine(Path.Combine(Path.GetDirectoryName(typeof(Silksong100Map).Assembly.Location), "icons"), name + ".png");
        if (File.Exists(f))
        {
            var t = new Texture2D(2, 2);
            if (t.LoadImage(File.ReadAllBytes(f))) sp = UnityEngine.Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0.5f, 0.5f), 100);
        }
        return pngs[name] = sp;
    }

    // Collected if any source says so: its PlayerData bool, its scene save flag, or (unique items) the item's own save data.
    bool Collected(Item it)
    {
        // a weaver door saves nothing when opened, and having Needolin is just when you need to find them: hide once the room behind was visited
        if (it.cat == "gate" && it.pd == "hasNeedolin")
            return it.check != null && it.check.StartsWith("visited:") && visited != null && visited.Contains(it.check.Substring(8));
        if (it.fish != null)
        {
            foreach (string[] f in it.fish) if (!Owned(f[0])) return false;
            return true;
        }
        if (!string.IsNullOrEmpty(it.pd) && PdBool(it.pd)) return true;
        if (it.cat == "misc" && it.icon == "Mossberry" && string.IsNullOrEmpty(it.keyId)) return AknidBerriesTaken();
        // Loddie's Tool Pouch saves no flag of its own: won his first pin challenge, or more pouches than the shops and Nuu's wish gave
        if (it.cat == "misc" && it.icon == "Tool Pouch Pickup")
        {
            PlayerData pd = PlayerData.instance;
            if (pd == null) return false;
            int others = (pd.GetBool("PurchasedBelltownToolPouch") ? 1 : 0) + (pd.GetBool("PurchasedPilgrimsRestToolPouch") ? 1 : 0);
            try { if (pd.QuestCompletionData.GetData("Journal").IsCompleted) others++; } catch { }
            return pd.GetInt("pinGalleriesCompleted") > 0 || pd.GetInt("ToolPouchUpgrades") > others;
        }
        if (!string.IsNullOrEmpty(it.keyId))
        {
            PersistentItemData<bool> data;
            SceneData sd = SceneData.instance;
            if (sd != null && sd.PersistentBools.TryGetValue(it.keyScene, it.keyId, out data) && data.Value) return true;
        }
        if (it.check != "item" || savedItems == null || string.IsNullOrEmpty(it.icon)) return false;
        SavedItem s;  // "A|B": the spot gives A or B depending on the game mode
        foreach (string n in it.icon.Split('|')) if (savedItems.TryGetValue(n, out s) && ItemOwned(s)) return true;
        return false;
    }

    // Mossberries carried by Aknids save no flag of their own (one sets mosstownAspidBerryCollected): count them.
    // Picked = held + 3 handed in for the wish + sold to the Druid afterwards; minus the ground ones picked = Aknid ones picked.
    // Only all-or-nothing: which Aknid is still carrying one cannot be told.
    bool AknidBerriesTaken()
    {
        PlayerData pd = PlayerData.instance;
        if (pd == null) return false;
        int picked, unknown = 0;
        try
        {
            var wish = pd.QuestCompletionData.GetData("Mossberry Collection 1");
            picked = pd.Collectables.GetData("Mossberry").Amount + (wish.IsCompleted || wish.WasEverCompleted ? 3 : 0) + pd.GetInt("druidMossBerriesSold");
        }
        catch { return false; }
        foreach (Item b in items)
        {
            if (b.cat != "misc" || b.icon != "Mossberry") continue;
            if (!string.IsNullOrEmpty(b.keyId)) { if (Collected(b)) picked--; }
            else if (!string.IsNullOrEmpty(b.pd) && PdBool(b.pd)) picked--;
            else unknown++;
        }
        return picked >= unknown;
    }

    // Only unhides the % the save holds: recounting a save that is not loaded gives wrong numbers (100% showed as 37%).
    static void ShowPercent(SaveStats __instance)
    {
        try { typeof(SaveStats).GetProperty("UnlockedCompletionRate", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic).SetValue(__instance, true, null); }
        catch { }
    }

    bool Bought(Buy b)
    {
        if (b.pd.Length > 0) return PdBool(b.pd);
        SavedItem s;
        foreach (string t in b.tools) if (savedItems != null && savedItems.TryGetValue(t, out s) && ItemOwned(s)) return true;
        return false;
    }

    bool Owned(string name)
    {
        SavedItem s;
        if (savedItems != null && savedItems.TryGetValue(name, out s)) return ItemOwned(s);
        // not loaded when the list was built (reelbugs load on demand): read its save data by name
        PlayerData pd = PlayerData.instance;
        if (pd == null) return false;
        try { return pd.Collectables.GetData(name).Amount > 0 || pd.ReelbugsDeposited.GetData(name).IsDeposited; } catch { return false; }
    }

    static bool ItemOwned(SavedItem s)
    {
        try
        {
            var tool = s as ToolItem; if (tool != null) return tool.IsUnlocked;
            var crest = s as ToolCrest; if (crest != null) return crest.IsUnlocked;
            // relics and handed-in mementos keep their own save data; SavedItem.GetSavedAmount() is not implemented for relics (logs an error)
            var relic = s as CollectableRelic; if (relic != null) return relic.SavedData.IsCollected || relic.SavedData.IsDeposited;
            if (s is CollectableItemMemento && PlayerData.instance.MementosDeposited.GetData(s.name).IsDeposited) return true;
            if (s is CollectableItemReelbug && PlayerData.instance.ReelbugsDeposited.GetData(s.name).IsDeposited) return true;  // pinned on the reelbug board
            return (s is CollectableItem || s is PlayerDataCollectable) && s.GetSavedAmount() > 0;
        }
        catch { }
        return false;
    }

    static readonly Dictionary<string, FieldInfo> pdFields = new Dictionary<string, FieldInfo>();
    // the vendor offers it already: its save bools and wishes ("!" = not, "quest:" = completed) as the game checks them
    static bool InShop(Buy b)
    {
        foreach (string c in b.need)
        {
            bool neg = c.StartsWith("!"); string k = neg ? c.Substring(1) : c; bool v = false;
            try { v = k.StartsWith("quest:") ? PlayerData.instance.QuestCompletionData.GetData(k.Substring(6)).IsCompleted : PdBool(k); } catch { }
            if (v == neg) return false;
        }
        return true;
    }

    static bool PdBool(string name)
    {
        PlayerData pd = PlayerData.instance;
        if (pd == null) return false;
        FieldInfo f;
        if (!pdFields.TryGetValue(name, out f)) pdFields[name] = f = typeof(PlayerData).GetField(name, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
        return f != null && f.FieldType == typeof(bool) && (bool)f.GetValue(pd);
    }

    // Text in the game's current language (ES_MX -> ES, unknown -> EN), else the Spanish fallback from items.tsv.
    string T(string key, string fallback)
    {
        string lang = "EN", s;
        try { lang = TeamCherry.Localization.Language.CurrentLanguage().ToString(); } catch { }
        if (texts.TryGetValue(lang + "\t" + key, out s)) return s;
        int cut = lang.IndexOf('_');
        if (cut > 0 && texts.TryGetValue(lang.Substring(0, cut) + "\t" + key, out s)) return s;
        return texts.TryGetValue("EN\t" + key, out s) ? s : fallback;
    }

    // F9: what is still missing in the area you are standing in, with the hints from the game data.
    void OnGUI()
    {
        if (!showList) return;
        if (style == null) style = new GUIStyle(GUI.skin.label) { richText = true, wordWrap = true };
        style.fontSize = Mathf.Max(14, Screen.height / 50);
        string kofi = "<size=" + (style.fontSize * 4 / 5) + "><i><color=#d3d1c7>" + T("kofi", "Do you like this mod? Support me: ko-fi.com/adriamartin") + "</color></i></size>";
        // Zone of the current scene: its map room, or the room of a shorter prefix (Bone_05_boss -> Bone_05).
        string scene = GameManager.instance != null ? GameManager.instance.sceneName.ToLowerInvariant() : "", area = null;
        while (area == null && scene.Length > 0)
        {
            if (!roomArea.TryGetValue(scene, out area)) area = null;
            int cut = scene.LastIndexOf('_');
            scene = cut > 0 ? scene.Substring(0, cut) : "";
        }
        if (area == null) area = "?";
        // opaque dark panel (the default box is see-through). The game unloads unused assets on scene changes,
        // which also frees a texture only a GUIStyle points to: keep it from unloading and rebuild it if it is gone.
        if (panel == null || panel.normal.background == null)
        {
            var tex = new Texture2D(1, 1) { hideFlags = HideFlags.DontUnloadUnusedAsset };
            tex.SetPixel(0, 0, new Color(0.04f, 0.04f, 0.06f, 0.92f)); tex.Apply();
            panel = new GUIStyle(GUI.skin.box) { padding = new RectOffset(14, 14, 12, 12) };
            panel.normal.background = tex;
        }
        if (savedItems == null) LoadSavedItems();  // the map may not have been opened yet
        var pending = new List<Item>();
        foreach (Item it in items)
            // ability gates ("gate") are map hints, not something you lack for 100%
            if ((!Extra.Contains(it.cat) || it.counts || activeItems.Contains(it.idx)) && it.cat != "gate" && it.cat != "lock" && it.area == area && Pending(it)) pending.Add(it);

        var shop = new List<Buy>();
        foreach (Buy b in buys) if (System.Array.IndexOf(b.areas, area) >= 0 && !Bought(b) && (!only107 || Counts(b) || b.cat == "craftmetal")) shop.Add(b);

        GUILayout.BeginArea(new Rect(20, 20, Screen.width * 0.4f, Screen.height * 0.7f), panel);
        GUILayout.Label("<b>" + T("pending", "{x} ({n})").Replace("{x}", T("z" + area, area)).Replace("{n}", pending.Count.ToString()) + "</b>\n<size=" + (style.fontSize * 4 / 5) + "><i>" +
                        (showUnmapped ? T("f10on", "F10: on") : T("f10off", "F10: off")).Replace("F10", kUnmapped.ToString()) + "\n" +
                        (only107 ? T("only107on", "F11: on") : T("only107off", "F11: off")).Replace("F11", kOnly107.ToString()) + " · PgUp / PgDn</i></size>" +
                        (only107 && target != null ? "\n<b>" + T("next", "Next: {x} ({n})").Replace("{x}", T("n" + target.id, target.name) + " · " + T("z" + target.area, target.area)).Replace("{n}", targetHops.ToString()) + "</b>" : "") +
                        (percent >= 0 ? "\n<b>" + T("progress", "{p}").Replace("{p}", Mathf.FloorToInt(percent) + "%") + "</b>" : ""), style);
        scroll = GUILayout.BeginScrollView(scroll);
        foreach (Item it in pending)
        {
            string hint = T("h" + it.id, it.hint);
            if (it.fish != null)  // the reelbugs this spot gives that you have not caught yet, with their chance and lure
            {
                var left = new List<string>();
                foreach (string[] f in it.fish)
                    if (!Owned(f[0])) left.Add(T("rb:" + f[0], f[0]) + " (" + f[1] + "%" + (f[2] != "0" ? ", " + T("lure" + f[2], "") : "") + ")");
                hint = string.Join(", ", left.ToArray()) + (hint.Length > 0 ? "\n    <i>" + hint + "</i>" : "");
            }
            GUILayout.Label("<b>" + T("c" + it.cat, it.cat) + "</b> · " + T("n" + it.id, it.name) + (it.counts || it.need != null ? "" : NoPct()) +
                            (hint.Length > 0 ? "\n    " + hint : ""), style);
        }
        if (shop.Count > 0) GUILayout.Label("\n<b>" + T("shop", "In shops ({n})").Replace("{n}", shop.Count.ToString()) + "</b>", style);
        foreach (Buy b in shop) GUILayout.Label(T("s" + b.n, "") + (Counts(b) || b.cat == "craftmetal" ? "" : NoPct()) + (InShop(b) ? "" : " — <i>" + T("sn" + b.n, "") + "</i>"), style);
        if (active.Count > 0) GUILayout.Label("\n<b>" + T("wishes", "Wishes ({n})").Replace("{n}", active.Count.ToString()) + "</b>", style);
        foreach (Wish w in active)
            GUILayout.Label("<b>" + T("q" + w.n, w.steps[w.steps.Length - 1]) + "</b>\n    " + T("qh" + w.n, ""), style);
        GUILayout.EndScrollView();
        GUILayout.Label(kofi, style);
        GUILayout.EndArea();
    }

    // shop items for the %: mask shards, spool fragments, tools, crafting kit and tool pouch upgrades (not lockets, craftmetal, relics)
    static bool Counts(Buy b) { return b.cat == "mask" || b.cat == "spool" || b.cat == "tool" || b.cat == "kit" || b.cat == "pouch"; }
    string NoPct() { return " <size=" + (style.fontSize * 4 / 5) + "><i><color=#9a9a9a>(" + T("no107", "does not count for the %") + ")</color></i></size>"; }

    // Logs where the map, a known room, a marker and the cameras are.
    void Diag()
    {
        if (map == null || root == null) { Debug.Log("[Silksong100Map] diag: no map"); return; }
        Transform t = map.transform;
        int hidden = 0, icons = 0;
        foreach (Item it in items) { if (it.marker && !it.marker.activeSelf) hidden++; if (it.marker && it.marker.transform.childCount > 0) icons++; }
        Debug.Log("[Silksong100Map] lang=" + T("pending", "?"));
        Debug.Log("[Silksong100Map] scene=" + UnityEngine.SceneManagement.SceneManager.GetActiveScene().name
            + " hero=" + (HeroController.instance != null ? HeroController.instance.transform.position.ToString("F2") : "?"));  // to add a marker at the exact spot
        Debug.Log("[Silksong100Map] map=" + t.name + " active=" + map.gameObject.activeInHierarchy + " pos=" + t.position.ToString("F3") +
                  " lossy=" + t.lossyScale.ToString("F3") + " markers=" + root.transform.childCount + " withIcon=" + icons + " collected=" + hidden +
                  " savedItems=" + (savedItems == null ? 0 : savedItems.Count) + " mapped=" + (mapped == null ? -1 : mapped.Count));
        foreach (Item it in items)
            if (it.marker && it.marker.activeSelf)
                Debug.Log("[Silksong100Map] visible " + it.cat + " | " + it.name + " | " + it.keyScene + "/" + it.keyId + " | pd=" + it.pd + " | icon=" + it.icon + " | check=" + it.check);
        foreach (Camera c in Camera.allCameras)
            Debug.Log("[Silksong100Map] cam " + c.name + " pos=" + c.transform.position.ToString("F3") + " near=" + c.nearClipPlane + " far=" + c.farClipPlane +
                      " seesMapLayer=" + ((c.cullingMask & (1 << map.gameObject.layer)) != 0));
    }

    // Dashed ring in the category colour around a see-through dark disc (ability gates).
    static Sprite MakeRing()
    {
        const int n = 64;
        var tex = new Texture2D(n, n, TextureFormat.RGBA32, false);
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
            {
                float dx = x + 0.5f - n / 2f, dy = y + 0.5f - n / 2f, d = Mathf.Sqrt(dx * dx + dy * dy) / (n / 2f);
                bool dash = ((int)((Mathf.Atan2(dy, dx) / Mathf.PI + 1) * 8)) % 2 == 0;  // 16 segments, every other one drawn
                tex.SetPixel(x, y, d > 1f ? Color.clear : d > 0.8f ? (dash ? Color.white : Color.clear) : new Color(0, 0, 0, 0.55f));
            }
        tex.Apply();
        return UnityEngine.Sprite.Create(tex, new Rect(0, 0, n, n), new Vector2(0.5f, 0.5f), n);
    }

    static Sprite MakeDot()
    {
        const int n = 32;
        var tex = new Texture2D(n, n, TextureFormat.RGBA32, false);
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
            {
                float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(n / 2f, n / 2f)) / (n / 2f);
                // white fill with a dark rim, tinted by SpriteRenderer.color
                tex.SetPixel(x, y, d > 1f ? Color.clear : d > 0.75f ? new Color(0, 0, 0, 1) : Color.white);
            }
        tex.Apply();
        return UnityEngine.Sprite.Create(tex, new Rect(0, 0, n, n), new Vector2(0.5f, 0.5f), n); // 1 unit wide, scaled by DotSize
    }

    static Color Hex(int rgb) { return new Color((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f); }
}

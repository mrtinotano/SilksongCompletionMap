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
using System.Linq;
using System.Reflection;
using BepInEx;
using HarmonyLib;
using UnityEngine;

[BepInPlugin("mrtinotano.silksong100map", "Silksong 107% In-Game Map", "2.0.8")]
public class Silksong100Map : BaseUnityPlugin
{
    class Item
    {
        public string cat, name, keyScene, keyId, pd, icon, check, hint, area, id, room;
        public int idx, cost;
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
    class Buy { public int n, cost, metal; public string pd, cat; public string[] areas, tools, need; }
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
        kOnly107 = Config.Bind("Keys", "Only107", KeyCode.F11, "Show only what counts for the game's completion % and lead to the nearest; press again for the next target, and after the last one it turns off").Value;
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
            buys.Add(new Buy { n = n, areas = p[0].Split(','), cat = p[1], pd = p[2], tools = p[3].Split(','), need = p.Length > 4 && p[4].Length > 0 ? p[4].Split(',') : new string[0],
                cost = p.Length > 5 ? int.Parse(p[5]) : 0, metal = p.Length > 6 ? int.Parse(p[6]) : 0 });
        }
        string gpath = Path.Combine(Path.GetDirectoryName(path), "graph.tsv");
        if (File.Exists(gpath))
            foreach (string line in File.ReadAllLines(gpath))
            {
                string[] p = line.Split('\t');
                if (p[0] == "s" && p.Length == 6)
                    sceneXf[p[1]] = new[] { F(p[2]), F(p[3]), F(p[4]), F(p[5]) };
                else if (p[0] == "l" && p.Length >= 4)
                    lowPart[p[1]] = new KeyValuePair<float[], string>(new[] { F(p[2]), p.Length > 4 ? F(p[4]) : float.MaxValue }, p[3]);
                else if (p[0] == "f" && p.Length == 4)  // a shore of that fishing spot's water
                {
                    List<Vector2> l; int i = int.Parse(p[1]);
                    if (!shores.TryGetValue(i, out l)) shores[i] = l = new List<Vector2>();
                    l.Add(new Vector2(float.Parse(p[2], CultureInfo.InvariantCulture), float.Parse(p[3], CultureInfo.InvariantCulture)));
                }
                else if (p[0] == "g" && p.Length == 4)
                    passReq[p[1] + ">" + p[2]] = p[3];
                else if (p[0] == "w" && p.Length >= 5)  // a wish board, or ("npc", when they are there) the character who gives it
                    boards[p[1]] = new Item { id = "board", idx = -400000 - boards.Count, cat = p.Length == 7 ? p[5] : "board",
                        req = p.Length == 7 && p[6].Length > 0 ? p[6].Split(',') : new string[0], scene = p[2], pos = new Vector2(F(p[3]), F(p[4])) };
                else if (p[0] == "n" && p.Length == 5)
                    npcs[p[1]] = new Item { id = "needle", idx = -700000 - npcs.Count, scene = p[2], pos = new Vector2(F(p[3]), F(p[4])) };
                else if (p[0] == "h" && p.Length == 5)
                    hunts[p[1]] = new Item { id = "hunt", idx = -450000 - hunts.Count, scene = p[2], pos = new Vector2(F(p[3]), F(p[4])) };
                else if (p[0] == "c" && p.Length == 5)
                    chimes.Add(new Item { id = "chime" + (chimes.Count + 1), idx = -800000 - chimes.Count, name = "Chime", scene = p[2], pos = new Vector2(F(p[3]), F(p[4])) });
                else if (p[0] == "b" && p.Length >= 6)
                    bosses[p[1]] = new Item { id = "b" + p[1], idx = -200000 - bosses.Count, name = p[5], scene = p[2], pos = new Vector2(F(p[3]), F(p[4])), req = p.Length > 6 ? p[6].Split(',') : new string[0] };
                else if (p[0] == "r" && p.Length == 7)
                    walled.Add(new KeyValuePair<string[], Rect>(new[] { p[1], p[2] }, Rect.MinMaxRect(F(p[3]), F(p[4]), F(p[5]), F(p[6]))));
                else if (p[0] == "t" && p.Length == 7)
                    stops.Add(new Stop { tube = p[1] == "tube", flag = p[2], scene = p[3], pos = new Vector2(F(p[4]), F(p[5])), cost = int.Parse(p[6]) });
                else if (p[0] == "m" && p.Length == 7)
                    mapMachines[p[1]] = new Item { id = "map", idx = -500000 - mapMachines.Count, cat = "map", pd = p[2], scene = p[3], area = p[1], pos = new Vector2(F(p[4]), F(p[5])), req = new string[0], cost = int.Parse(p[6]) };
                else if (p[0] == "v" && p.Length == 5)
                    vendors[p[1]] = new Item { scene = p[2], pos = new Vector2(F(p[3]), F(p[4])) };
                else if (p[0] == "e" && p.Length == 5)
                {
                    List<Exit> l;
                    if (!exits.TryGetValue(p[1], out l)) exits[p[1]] = l = new List<Exit>();
                    l.Add(new Exit { to = p[2], pos = new Vector2(F(p[3]), F(p[4])) });
                }
            }
        Debug.Log("[Silksong100Map] loaded " + items.Count + " markers, " + wishes.Count + " wishes, " + texts.Count + " texts");
    }

    // F11: on with the nearest target, then the next one each time; past the last one, off
    void NextTarget()
    {
        if (!only107) { only107 = true; skipped.Clear(); seen.Clear(); goalIdx = int.MinValue; target = null; Refresh(); return; }
        if (target != null) seen.Add(target.scene + target.pos);
        while (target != null && seen.Contains(target.scene + target.pos)) Skip();  // the same map, board or boat first, for something else
        if (target == null) { only107 = false; skipped.Clear(); seen.Clear(); }
        Refresh();
    }

    void Skip()
    {
        bool more = skipped.Add(goalIdx);
        goalIdx = int.MinValue; target = null;
        if (more) UpdateRoute();
    }

    void Update()
    {
        if (Input.GetKeyDown(kShow)) { show = !show; if (root) root.SetActive(show); }
        if (Input.GetKeyDown(kExtra)) { showExtra = !showExtra; if (root) Destroy(root); root = null; }
        if (Input.GetKeyDown(kDiag)) { Refresh(); Diag(); }
        if (Input.GetKeyDown(kList)) showList = !showList;
        // the game hides the cursor, so the panel scrolls with the wheel anywhere or PgUp / PgDn (GUI clamps the range)
        if (showList)
        {
            float page = Screen.height * 0.35f;
            scroll.y = Mathf.Max(0, scroll.y - Input.mouseScrollDelta.y * page / 4
                + (Input.GetKeyDown(KeyCode.PageDown) ? page : 0) - (Input.GetKeyDown(KeyCode.PageUp) ? page : 0));
        }
        if (Input.GetKeyDown(kUnmapped)) { showUnmapped = !showUnmapped; nextRefresh = 0; }
        if (Input.GetKeyDown(kOnly107)) NextTarget();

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
        // Working the route out takes a while: only with the map (or the F9 list) open, at once when it opens and then every second
        bool open = showList || MapOpen();
        if (open && (!wasOpen || Time.unscaledTime > nextRefresh)) Refresh();
        wasOpen = open;
        if (Time.unscaledTime > nextPercent) CountPercent();
    }

    // closing the map leaves it active and only switches its zones off (GameMap.DisableAllAreas, which skips these)
    static readonly string[] NotZones = { "Compass Icon", "Shade Pos", "Map Markers", "Flea Tracker Markers", "Pan Audio Loop" };
    bool MapOpen()
    {
        if (map == null || !map.gameObject.activeInHierarchy) return false;
        foreach (Transform t in map.transform)
            if (t.gameObject.activeSelf && (root == null || t != root.transform) && System.Array.IndexOf(NotZones, t.name) < 0) return true;
        return false;
    }

    bool wasOpen;
    float nextPercent;
    double refreshMs;  // how long the last refresh took, for the F8 log

    void CountPercent()  // also keeps the % the game saves up to date
    {
        nextPercent = Time.unscaledTime + 10f;
        if (PlayerData.instance != null)
            try { PlayerData.instance.CountGameCompletion(); percent = PlayerData.instance.completionPercentage; } catch { }
    }

    void Refresh()
    {
        var watch = System.Diagnostics.Stopwatch.StartNew();
        nextRefresh = Time.unscaledTime + 1f;
        LoadLive();
        LoadWishes();
        if (savedItems == null && only107) LoadSavedItems();
        if (mapped == null && only107) LoadMapped();
        PlayerData pv = PlayerData.instance;  // rooms you have been in change as you walk: the guide needs them fresh
        if (only107 && pv != null && pv.scenesVisited != null) visited = new HashSet<string>(pv.scenesVisited, System.StringComparer.OrdinalIgnoreCase);
        // the Curvesickle is worth the same 1% as the Curveclaw: it only counts once you have handed that over
        foreach (Item it in items) if (it.icon == "Curve Claws Upgraded") it.counts = !Owned("Curve Claws");
        UpdateRoute();
        CountPercent();
        if (root != null && MapOpen())
        {
            LoadMapped();
            if (!map.IsOnIslandMap(out here)) here = null;
            foreach (Item it in items)
                if (it.marker) { it.marker.SetActive(Visible(it)); if (it.fish != null && it.marker.activeSelf) FishIcon(it); }
        }
        refreshMs = watch.Elapsed.TotalMilliseconds;
    }

    // ---- F11 guide: breadth-first search over the room exits from the current scene to the nearest pending item that counts
    // (or is needed for what counts) and whose ability / act conditions you meet; drawn as dots from you, door by door.
    // ponytail: rooms counted as hops, not walking distance; no Bellway / Ventrica shortcuts. Add weights if routes look odd.
    // Bellway and Ventrica stations: from an open one you ride to any other open one
    class Stop { public bool tube; public string flag, scene; public Vector2 pos; public int cost; }
    readonly List<Stop> stops = new List<Stop>();
    const float RideCost = 2;  // map units, about two rooms: a ride is not worth it for next door
    const string Rasher = "Courier Supplies Gourmand";  // any fast travel breaks it (wiki)
    const float TollCost = 3;  // extra for a station still to pay: only when the ride saves more than that
    static bool BeastAround() { return PdBool("defeatedBellBeast") && (!PdBool("blackThreadWorld") || PdBool("UnlockedFastTravelTeleport")); }
    // closed, but once there you can pay its toll and ride from it
    // ponytail: one toll at a time against your rosaries; a way with two is checked again after the first
    bool CanUnlock(Stop s) { return s.cost > 0 && !PdBool(s.flag) && (s.tube || BeastAround()) && Money() >= s.cost; }
    bool StopOpen(Stop s)
    {
        if (s.flag == "any") return stops.Exists(o => o.tube == s.tube && o.flag != "any" && PdBool(o.flag));  // the Terminus opens with any other Ventrica (wiki)
        // Act 3: no Bell Beast until the Bell Eater is beaten, which gives the Beastling Call (wiki)
        if (!s.tube && !BeastAround()) return false;
        return PdBool(s.flag);
    }
    class Exit { public string to; public Vector2 pos; }
    readonly Dictionary<string, float[]> sceneXf = new Dictionary<string, float[]>();  // scene -> map x0, y0, scale x, scale y
    readonly List<KeyValuePair<string[], Rect>> walled = new List<KeyValuePair<string[], Rect>>();  // "r scene node x0 y0 x1 y1": in that box the hero is in node (a part shut off by walls)
    readonly Dictionary<string, KeyValuePair<float[], string>> lowPart = new Dictionary<string, KeyValuePair<float[], string>>();  // "l scene y node [x]": below y (and left of x) the hero is in node (a room cut by a gate)
    readonly Dictionary<string, List<Exit>> exits = new Dictionary<string, List<Exit>>();
    readonly Dictionary<string, Item> vendors = new Dictionary<string, Item>();  // shop zone -> where its vendor stands
    readonly Dictionary<string, Item> boards = new Dictionary<string, Item>();  // wish (last step) -> its board, for wishes whose reward counts
    readonly Dictionary<string, Item> npcs = new Dictionary<string, Item>();  // Plinney and who gives Pale Oil
    readonly Dictionary<string, Item> bosses = new Dictionary<string, Item>();  // save flag -> the boss that sets it, for items behind "pre:<flag>"
    readonly Dictionary<string, string> passReq = new Dictionary<string, string>();  // "from>to" -> save flags the way needs, comma separated
    bool anyFare;  // look for a way as if the boat were free
    bool CanPass(string a, string b)
    {
        string pds;
        if (passReq.TryGetValue(a + ">" + b, out pds))
            foreach (string pd in pds.Split(','))
                if (pd.StartsWith("lock:") ? !anyKey && !LockOpen(pd.Substring(5)) : pd.StartsWith("open:") ? !GateOpen(pd.Substring(5))
                    : pd.StartsWith("fare:") ? !anyFare && Money() < int.Parse(pd.Substring(5)) && !PdBool("UnlockedBaySubmersible")  // Boatbug's boat, until you have your own
                    : !Met(pd)) return false;
        return true;
    }
    // "scene/id": a gate whose lever is on the far side, opened already in this save
    static bool GateOpen(string gate)
    {
        int i = gate.IndexOf('/');
        PersistentItemData<bool> data;
        SceneData sd = SceneData.instance;
        return live.Contains(gate) || sd != null && sd.PersistentBools.TryGetValue(gate.Substring(0, i), gate.Substring(i + 1), out data) && data.Value;
    }
    // Sharpshoal Reef: the telescope rises once its chimes are hit in order; leaving the room or a wrong one starts them over
    readonly List<Item> chimes = new List<Item>();
    readonly Dictionary<string, Item> hunts = new Dictionary<string, Item>();  // wish -> where what it asks for is hunted
    static readonly FieldInfo nextHit = typeof(HitSequence).GetField("nextHitIndex", BindingFlags.NonPublic | BindingFlags.Instance);
    Item NextChime(Item telescope)
    {
        if (chimes.Count == 0 || GateOpen("Bay_Island_Test/Chime Sequence")) return telescope;
        var seq = FindAnyObjectByType<HitSequence>();
        int i = seq != null && seq.gameObject.scene.name == "Bay_Island_Test" && nextHit != null ? (int)nextHit.GetValue(seq) : 0;
        return i < chimes.Count ? chimes[i] : telescope;
    }
    // what this room has picked up, broken or opened since you came in: the game only saves it when you leave or rest
    static readonly HashSet<string> live = new HashSet<string>();
    static void LoadLive()
    {
        live.Clear();
        foreach (var o in FindObjectsByType<PersistentBoolItem>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            try { if (o.GetCurrentValue()) live.Add(o.ItemData.SceneName + "/" + o.ItemData.ID); } catch { }
    }
    // a Simple Key door: opened already, or you carry a key to open it
    bool LockOpen(string flag)
    {
        if (flag.IndexOf('/') > 0) return GateOpen(flag) || Keys() > 0;  // "scene/id": one without a mark on the map (the telescope that finds the Manor)
        foreach (Item it in items)
            if (it.cat == "lock" && (it.keyId == flag || it.pd == flag)) return Collected(it) || Keys() > 0;
        return true;
    }
    static int Keys() { try { return PlayerData.instance.Collectables.GetData("Simple Key").Amount; } catch { return 0; } }
    // the goal F11 marks: it stays, whatever comes up nearer (even if you die and wake up far off), until it is done, out of reach or F11 is pressed
    int goalIdx = int.MinValue;
    bool goalLate, goalFare;  // it was found with late / anyFare on
    bool pinned;  // looking for the way to that goal only
    readonly HashSet<int> skipped = new HashSet<int>();  // passed over with F11, until what you chose is done
    readonly HashSet<string> seen = new HashSet<string>();  // the spots this round of F11 has shown
    const float MapDetour = 6;  // map units, about six rooms: a map farther than the goal by more than this is not on the way
    GameObject route; string routeKey; Item target; int targetHops; Sprite routeDot, routeRing;
    Dictionary<string, float> reached;  // rooms the last F11 search got to, for F8
    static float F(string s) { return float.Parse(s, CultureInfo.InvariantCulture); }

    // passes over the goals, each only if the one before found nothing: what you can get now; then what only opens the next act
    // (late); then also what you have no rosaries for (anyFare)
    bool late, anyKey;
    bool CanReach(Item it) { return System.Array.TrueForAll(it.req, Met); }

    // one condition of an item, step, wish giver or shop
    bool Met(string c)
    {
        if (c.StartsWith("!")) return !Met(c.Substring(1));
        int cut = c.IndexOf(':');
        PlayerData pd = PlayerData.instance;
        if (pd == null) return false;
        if (cut < 0) return PdBool(c);  // a save bool (hasX, defeatedX...)
        string k = c.Substring(0, cut), v = c.Substring(cut + 1);
        try
        {
            switch (k)
            {
                case "room": return Met(v);
                case "via": case "step": case "story": return true;  // story: the main story's next step, always wanted
                case "pre": return PdBool(v);  // done somewhere else first (the Widow before Loddie's pouch)
                case "quest": return pd.QuestCompletionData.GetData(v).IsCompleted;  // a wish done first
                case "on": { var q = pd.QuestCompletionData.GetData(v); return q.IsAccepted && !q.IsCompleted; }
                case "avail": { var q = QuestManager.GetQuest(v); return q != null && (q.IsAvailable || q.IsAccepted || q.IsCompleted); }  // on its board, or taken from there
                case "own": return Owned(v);  // an item you must carry (Curveclaw for its upgrade)
                case "have": { string[] f = v.Split(':'); return pd.Collectables.GetData(f[1]).Amount >= int.Parse(f[0]); }  // "have:<n>:<item>": that many of it
                case "metal": return Metal() >= int.Parse(v);  // crafted here with Craftmetal
                // "fetched:<wish>/<item>": not while that wish is taken and you lack what it asks for
                case "fetched": { string[] f = v.Split('/'); return !Met("on:" + f[0]) || Owned(f[1]); }
                case "late": return late;
                case "points": return PointsShort() || v != "" && Met(v);  // a wish that only pays: while Act 3 lacks wish points, or for that other reason
                case "taken": { var q = pd.QuestCompletionData.GetData(v); return q.IsAccepted || q.IsCompleted; }  // that wish, done or not
                case "money": return anyFare || Money() >= int.Parse(v);
                case "open": return GateOpen(v);  // something broken, pressed or opened
                case "act": return GateOpen(v.Split('|')[pd.blackThreadWorld ? 1 : 0]);  // "act:<gate>|<another in its place in Act 3>"
                case "int": { string[] f = v.Split(':'); return pd.GetInt(f[1]) >= int.Parse(f[0]); }  // "int:<n>:<save number>"
                case "wishes": { string[] f = v.Split(':'); return f[1].Split('/').Count(WishDone) >= int.Parse(f[0]); }  // "wishes:<n>:<wish>/<wish>..."
                case "relic": return items.Exists(i => i.cat == "relic" && Owned(i.icon));  // any, for Scrounge
                case "caravan": return (int)pd.CaravanTroupeLocation == int.Parse(v);  // 0 the Marrow, 1 Greymoor, 2 Blasted Steps, 3 Fleatopia
                // the caravan moves on by the fleas freed; its last gift takes every one, Kratt, Vog and the giant flea too
                case "fleas": return v == "all" ? !items.Exists(i => i.cat == "flea" && !Collected(i)) : pd.SavedFleasCount >= int.Parse(v);
                case "hearts": return new[] { "Flower", "Coral", "Hunter", "Clover" }.Count(h => PdBool("CollectedHeart" + h)) >= int.Parse(v);
                case "tools": return ToolItemManager.GetUnlockedTools().Count() >= int.Parse(v);
                case "bugs": return items.Where(i => i.fish != null).SelectMany(i => i.fish).Select(f => f[0]).Distinct().Count(Owned) >= int.Parse(v);
                case "slots": return Slots() + pd.Collectables.GetData("Crest Socket Unlocker").Amount >= int.Parse(v);
            }
        }
        catch { }
        return false;
    }

    // crest slots open, as Eva counts them (the game's CountCrestUnlockPoints: not the Hunter's)
    static int Slots()
    {
        int n = 0;
        foreach (ToolCrest c in ToolItemManager.GetAllCrests())
        {
            if (c.ExcludeUpgradePoints || c.IsHidden || c.IsUpgradedVersionUnlocked || !c.IsUnlocked) continue;
            var saved = c.SaveData.Slots;
            for (int i = 0; i < c.Slots.Length; i++)
                if (!c.Slots[i].IsLocked || saved != null && i < saved.Count && saved[i].IsUnlocked) n++;
        }
        return n;
    }

    // Soul Snare, the way into Act 3, asks for points from other wishes (17): still short of them?
    static bool PointsShort()
    {
        var groups = (QuestCompleteTotalGroup[])typeof(FullQuestBase).GetField("requiredCompleteTotalGroups", BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance).GetValue(QuestManager.GetQuest("Soul Snare Pre"));
        return groups.Any(g => g.CurrentValueCount < (float)typeof(QuestCompleteTotalGroup).GetField("target", BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance).GetValue(g));
    }

    static int Metal() { try { return PlayerData.instance.Collectables.GetData("Tool Metal").Amount; } catch { return 0; } }

    string CurrentScene() { return GameManager.instance != null ? GameManager.instance.sceneName.ToLowerInvariant() : ""; }

    // zone -> its map's save bool and Shakra's "MapperLeft" suffix: no map yet and Shakra still there = buy it first
    // ponytail: map prices are not checked (Shakra's stock is not in shops.json); add them if the guide sends you there broke
    static readonly Dictionary<string, string[]> AreaMap = new Dictionary<string, string[]> {
        {"Bone", new[] {"HasBoneforestMap", "BoneForest"}}, {"Dock", new[] {"HasDocksMap", "Docks"}}, {"Wilds", new[] {"HasWildsMap", "Wilds"}},
        {"Crawl", new[] {"HasCrawlMap", "Crawl"}}, {"Greymoor", new[] {"HasGreymoorMap", "Greymoor"}}, {"Belltown", new[] {"HasBellhartMap", "Bellhart"}},
        {"Shellwood", new[] {"HasShellwoodMap", "Shellwood"}}, {"Ant", new[] {"HasHuntersNestMap", "HuntersNest"}}, {"Blasted_Steps", new[] {"HasJudgeStepsMap", "JudgeSteps"}},
        {"Dust", new[] {"HasDustpensMap", "Dustpens"}}, {"Peak", new[] {"HasPeakMap", "Peak"}}, {"Swamp", new[] {"HasSwampMap", "Shadow"}},
        {"Coral_Caves", new[] {"HasCoralMap", "CoralCaverns"}} };
    readonly Dictionary<string, Item> mapMachines = new Dictionary<string, Item>();  // the Citadel sells its maps in machines
    // where that zone's map is without Shakra: a machine, or a map lying somewhere; null = you have it, or there is none
    Item MapSpot(string area)
    {
        Item m;
        if (mapMachines.TryGetValue(area, out m) && !(area == "Cradle" && PdBool("blackThreadWorld"))) return !PdBool(m.pd) ? m : null;  // even without the rosaries: you pick them up on the way
        return items.Find(i => i.cat == "map" && i.area == area && !Collected(i) && CanReach(i));
    }
    bool NeedMap(string area)
    {
        string[] m;
        if (string.IsNullOrEmpty(area)) return false;
        return MapSpot(area) != null || AreaMap.TryGetValue(area, out m) && !PdBool(m[0]) && !PdBool("MapperLeft" + m[1]) && items.Exists(i => i.cat == "mapper" && i.area == area);
    }

    static readonly string[] Moves = { "hasDash", "hasBrolly", "hasWalljump", "hasNeedolin", "hasHarpoonDash", "hasDoubleJump", "hasSuperJump" };
    static readonly string[] Act1Bells = { "bellShrineBoneForest", "bellShrineGreymoor", "bellShrineShellwood", "bellShrineWilds", "bellShrineBellhart" };

    // Act 3 stops the Bellways until the Bell Eater is beaten: it comes at the first one you call from, then only there (wiki)
    List<Item> BellEater()
    {
        Item b; var l = new List<Item>();
        if (!bosses.TryGetValue("UnlockedFastTravelTeleport", out b) || !StepWanted("UnlockedFastTravelTeleport", b)) return l;
        string[] flag = { "", "defeatedBellBeast", "UnlockedDocksStation", "UnlockedBoneforestEastStation", "UnlockedGreymoorStation", "UnlockedBelltownStation", "UnlockedCoralTowerStation", "", "",
            "UnlockedCityStation", "", "UnlockedPeakStation", "UnlockedShellwoodStation", "defeatedBellBeast", "UnlockedShadowStation", "UnlockedAqueductStation" };  // by FastTravelLocations
        int at = PdBool("bellCentipedeAppeared") ? (int)PlayerData.instance.FastTravelNPCLocation : 0;
        string only = at > 0 && at < flag.Length ? flag[at] : "";
        foreach (Stop s in stops)
        {
            string z;
            if (s.tube || !PdBool(s.flag) || only != "" && s.flag != only) continue;
            l.Add(new Item { id = b.id, idx = b.idx, cat = b.cat, name = b.name, scene = s.scene, area = roomArea.TryGetValue(s.scene, out z) ? z : "", pos = s.pos, req = b.req });
        }
        return l;
    }

    // Needle upgrades come before anything else (but the maps of the zones on the way), but only the steps sure to work now (wiki): Plinney sharpens it free once the Widow is beaten,
    // then for a Pale Oil each, the 3rd and 4th also for rosaries. Oils: one lying in the Vaults, Mergwin's wish, the flea festival (Act 3).
    // reach: can you walk to that room now
    Dictionary<string, List<Item>> NeedleGoals(System.Func<string, bool> reach, bool broke = false)
    {
        var goals = new Dictionary<string, List<Item>>();
        PlayerData pd = PlayerData.instance;
        int done = pd != null ? pd.GetInt("nailUpgrades") : 4, oil = 0;
        if (done >= 4 || npcs.Count == 0) return goals;
        try { oil = pd.Collectables.GetData("Pale_Oil").Amount; } catch { }
        System.Action<Item> add = it =>
        {
            List<Item> l;
            if (!goals.TryGetValue(it.scene, out l)) goals[it.scene] = l = new List<Item>();
            l.Add(it);
        };
        System.Action<string, string, string> npc = (who, text, en) =>
        {
            Item n; string z;
            if (!npcs.TryGetValue(who, out n)) return;
            n.name = T(text, en); n.area = roomArea.TryGetValue(n.scene, out z) ? z : "";
            add(n);
        };
        bool act3 = PdBool("blackThreadWorld");
        int[] price = { 0, 0, 450, 680 };
        if (PdBool("spinnerDefeated") && (!act3 || PdBool("savedPlinney")) && (done == 0 || oil > 0) && (broke || Money() >= price[done])) npc("Plinney", "q1", "Pinmaster's Oil");
        // Act 3: he is at a grave in Shellwood, attacked, but only once you have been at his door in Bellhart (the game's scripts); the Bell Eater first if it is closer, the way is long without Bellways
        Item grave;
        if (act3 && !PdBool("savedPlinney") && PdBool("spinnerDefeated") && (done == 0 || oil > 0) && (broke || Money() >= price[done]) && bosses.TryGetValue(PdBool("sawPlinneyLeft") ? "savedPlinney" : "sawPlinneyLeft", out grave))
        {
            string z; grave.area = roomArea.TryGetValue(grave.scene, out z) ? z : "";
            add(grave); BellEater().ForEach(add);
        }
        if (broke) return goals;  // only him: the upgrade waits for the rosaries, once nothing else is left
        if (done + oil >= 4) return goals;
        foreach (Item it in items) if (it.cat == "paleoil" && !Collected(it) && CanReach(it)) add(it);
        // the festival: all fleas found and it is on (Mooshka's wish)
        if (act3 && (PdBool("FleaGamesCanStart") || PdBool("FleaGamesStarted")) && !WishDone("Flea Games")) npc("FleaGames", "q45", "Ecstasy of the End");
        // Mergwin's wish: only if each of the five dishes is handed in, in your pocket or can be had now
        if (PdBool("GotGourmandReward") || WishDone("Great Gourmand") || !reach(npcs["Mergwin"].scene)) return goals;
        // the rasher spoils in 6 minutes: with it in hand, straight to him and nothing else
        if (Owned(Rasher)) { goals.Clear(); npc("Mergwin", "q24", "Great Taste of Pharloom"); return goals; }
        var steps = new List<System.Action>();
        bool sure = true, rasher = false;
        string[] flag = { "Stew", "Nectar", "Coral", "Egg", "Meat" }, dish = { "Mossberry Stew", "Vintage Nectar", "Coral Ingredient", "Pickled Roach Egg", Rasher };
        for (int i = 0; i < dish.Length && sure; i++)
        {
            if (PdBool("GourmandGiven" + flag[i])) continue;
            if (Owned(dish[i])) continue;
            string who = i == 0 ? "Druid" : i == 4 ? "Couriers" : i == 1 && !PdBool("HalfwayNectarPaid") ? "Creige" : null;
            if (i == 4 && !WishDone("Save Courier Tall"))
            {
                // both couriers must be back home first: wish board, then the lost courier (the second wish opens once Mergwin's is taken)
                Item tipp = items.Find(x => x.icon == "Save Courier Short"), pill = items.Find(x => x.icon == "Save Courier Tall");
                bool first = !WishDone(tipp.icon);
                Item lost = first ? tipp : pill;
                sure = PdBool("spinnerDefeated") && reach(npcs["Board"].scene) && reach(npcs[who].scene) && CanReach(pill) && reach(pill.scene) && (!first || CanReach(tipp) && reach(tipp.scene));
                rasher = true;
                FullQuestBase q = null;
                try { q = QuestManager.GetQuest(lost.icon); } catch { }
                if (q != null && q.IsAccepted) steps.Add(() => add(lost));  // granted on the spot; with nothing to count, CanComplete is always true
                else steps.Add(() => npc("Board", first ? "q12" : "q18", first ? "My Missing Courier" : "My Missing Brother"));
                continue;
            }
            if (who != null)
            {
                sure = reach(npcs[who].scene) && (i == 0 || (i == 4 || Money() >= 480 && !pd.IsAnyCursed));
                if (i == 4) rasher = true; else steps.Add(() => npc(who, "q24", "Great Taste of Pharloom"));
                continue;
            }
            Item it = items.Find(x => x.icon == dish[i]);  // lying somewhere
            sure = it != null && !Collected(it) && CanReach(it) && reach(it.scene);
            if (sure) steps.Add(() => add(it));
        }
        if (!sure) return goals;
        // ask first; the rasher spoils on the way, so it is fetched last and taken straight to him
        if (!pd.GourmandQuestAccepted || steps.Count == 0 && !rasher) npc("Mergwin", "q24", "Great Taste of Pharloom");
        else if (steps.Count == 0) npc("Couriers", "q24", "Great Taste of Pharloom");
        else foreach (var s in steps) s();
        return goals;
    }
    static bool WishDone(string quest) { try { var q = PlayerData.instance.QuestCompletionData.GetData(quest); return q.IsCompleted || q.WasEverCompleted; } catch { return false; } }

    class ByDistance : IComparer<KeyValuePair<float, string>>
    {
        public int Compare(KeyValuePair<float, string> a, KeyValuePair<float, string> b) { int c = a.Key.CompareTo(b.Key); return c != 0 ? c : string.CompareOrdinal(a.Value, b.Value); }
    }

    void UpdateRoute()
    {
        if (goalIdx != int.MinValue)
        {
            pinned = true; late = goalLate; anyFare = goalFare;
            bool there = FindRoute();
            pinned = late = anyFare = false;
            if (there) return;
            goalIdx = int.MinValue; skipped.Clear(); seen.Clear();  // done: the nearest again
        }
        FindRoute();
    }

    // false: no way to the pinned goal, or nothing to go for
    bool FindRoute()
    {
        target = null;
        string start = CurrentScene();
        KeyValuePair<float[], string> low;
        if (HeroController.instance != null)
            foreach (var w in walled)
                if (w.Key[0] == start && w.Value.Contains((Vector2)HeroController.instance.transform.position)) { start = w.Key[1]; break; }
        if (lowPart.TryGetValue(start, out low) && HeroController.instance != null)
        {
            Vector3 hp = HeroController.instance.transform.position;
            if (hp.y < low.Key[0] && hp.x < low.Key[1]) start = low.Value;
        }
        if (!only107 || !sceneXf.ContainsKey(start)) { DrawRoute(null, null); return true; }
        var want = new Dictionary<string, List<Item>>();
        // Shakra's last wish (the Throwing Ring) waits for all her maps: also those of zones with nothing left
        var needMap = new HashSet<string>(PdBool("hasDoubleJump") && !Owned("Shakra Ring") ? AreaMap.Keys.Where(NeedMap) : new string[0]);
        bool relics = late && !PdBool("blackThreadWorld") && !PdBool("BelltownRelicDealerGaveRelic") && !Met("relic:");  // Bellhart's restoration waits for one sold to Scrounge
        var unmapped = new Dictionary<string, List<Item>>();
        var moves = new Dictionary<string, List<Item>>();  // movement abilities you can get now: they open the most, so before anything else
        foreach (Item it in items)
            if ((it.counts || it.need != null || relics && it.cat == "relic") && it.cat != "gate" && it.cat != "lock" && !Collected(it) && CanReach(it))  // also rooms not on your map yet: the ring marks the spot
            {
                // "via:<room>": only reached coming in from that room (the top of Greymoor's tower): listed under it, the last step is added below
                string via = System.Array.Find(it.req, r => r.StartsWith("via:"));
                string key = via != null ? via.Substring(4) : it.scene;
                bool noMap = NeedMap(it.area);  // Shakra first, below; these only if she can't be reached
                if (noMap) needMap.Add(it.area);
                var into = noMap ? unmapped : want;
                List<Item> l;
                if (!into.TryGetValue(key, out l)) into[key] = l = new List<Item>();
                l.Add(it);
                if (it.cat != "ability" || System.Array.IndexOf(Moves, it.pd) < 0) continue;
                if (!moves.TryGetValue(key, out l)) moves[key] = l = new List<Item>();
                l.Add(it);
            }
        // the maps you miss count like any other goal, by distance; the things of those zones come once nothing else is left
        foreach (Item m in items)
            if (m.cat == "mapper" && needMap.Contains(m.area))
            {
                List<Item> l;
                if (!want.TryGetValue(m.scene, out l)) want[m.scene] = l = new List<Item>();
                l.Add(m);
            }
        foreach (string area in needMap)
        {
            Item m = MapSpot(area);
            if (m == null) continue;
            if (m.id == "map") m.name = T("cmap", "Maps");
            List<Item> l;
            if (!want.TryGetValue(m.scene, out l)) want[m.scene] = l = new List<Item>();
            l.Add(m);
        }
        // a boss still to beat that opens something that counts (Sister Splinter before Cling Grip): go fight it
        foreach (var kv in bosses)
            if (StepWanted(kv.Key, kv.Value))
            {
                if (kv.Key == "UnlockedFastTravelTeleport") { foreach (Item e in BellEater()) { List<Item> at; if (!want.TryGetValue(e.scene, out at)) want[e.scene] = at = new List<Item>(); at.Add(e); } continue; }
                Item b = kv.Key == "DiscoveredLocation_Fort" ? NextChime(kv.Value) : kv.Value; string room;
                b.area = roomArea.TryGetValue(b.scene, out room) ? room : "";
                List<Item> l;
                var into = System.Array.IndexOf(b.req, "story:hasSuperJump") >= 0 && !PdBool("hasSuperJump") ? moves : want;  // on the way to a movement ability: as early as one
                if (!into.TryGetValue(b.scene, out l)) into[b.scene] = l = new List<Item>();
                l.Add(b);
            }
        // a wish whose reward counts (a Mask Shard, a Tool Pouch): take it at the board or from who gives it, do it, hand it in there
        foreach (Wish w in wishes)
        {
            Item b; FullQuestBase q;
            if (!boards.TryGetValue(w.steps[w.steps.Length - 1], out b) || !CanReach(b)) continue;
            try { q = QuestManager.GetQuest(w.steps[w.steps.Length - 1]); if (q == null || q.IsCompleted || q.WasEverCompleted) continue; }
            catch { continue; }
            List<Item> l;
            // nothing to count (Trail's End, a rescue): CanComplete is true as soon as it is taken, but the job is done on the spot, not at the board
            bool onSpot = w.items.Length > 0 && q.Targets.All(t => t.HideInCount);
            if (q.IsAccepted ? q.CanComplete && !onSpot : q.IsAvailable && CanPay(q))
            {
                string room;
                b.area = roomArea.TryGetValue(b.scene, out room) ? room : "";
                b.name = (b.cat == "npc" ? "" : T("board", "Wish board") + ": ") + T("q" + w.n, w.steps[w.steps.Length - 1]);
                if (!want.TryGetValue(b.scene, out l)) want[b.scene] = l = new List<Item>();
                l.Add(b);
            }
            else if (q.IsAccepted)
            {
                Item hunt; string room;
                if (hunts.TryGetValue(w.steps[w.steps.Length - 1], out hunt))
                {
                    hunt.area = roomArea.TryGetValue(hunt.scene, out room) ? room : "";
                    hunt.name = T("q" + w.n, w.steps[w.steps.Length - 1]);
                    if (!want.TryGetValue(hunt.scene, out l)) want[hunt.scene] = l = new List<Item>();
                    l.Add(hunt);
                }
                foreach (int i in w.items)
                {
                    Item it = items[i];
                    if (Collected(it) || !CanReach(it)) continue;
                    if (!want.TryGetValue(it.scene, out l)) want[it.scene] = l = new List<Item>();
                    l.Add(it);
                }
            }
        }
        // end of Act 1 (wiki): ring the 5 Bellshrines with the Needolin, then the Last Judge at the Grand Gate opens the Citadel
        if (PdBool("hasNeedolin") && !PdBool("defeatedLastJudge"))
        {
            bool rung = true;
            foreach (Item g in items)
                if (g.cat == "gate" && System.Array.IndexOf(Act1Bells, g.pd) >= 0 && !PdBool(g.pd))
                {
                    rung = false;
                    List<Item> l;
                    if (!want.TryGetValue(g.scene, out l)) want[g.scene] = l = new List<Item>();
                    l.Add(new Item { id = "bell", idx = -300000 - g.idx, name = "Bellshrine", scene = g.scene, area = g.area, pos = g.pos });
                }
            Item judge;
            if (rung && bosses.TryGetValue("defeatedLastJudge", out judge))
            {
                string room;
                judge.area = roomArea.TryGetValue(judge.scene, out room) ? room : "";
                List<Item> l;
                if (!want.TryGetValue(judge.scene, out l)) want[judge.scene] = l = new List<Item>();
                l.Add(judge);
            }
        }
        // shops: something that counts (or Craftmetal), on sale already and that you can pay, rosaries and Craftmetal
        int geo = Money(), metal = Metal();
        foreach (Buy b in buys)
        {
            Item v;
            if (b.areas.Length > 1 && Counts(b) && (b.cost <= geo || anyFare) && !Bought(b))  // the Compass: from Shakra, wherever she still is
                foreach (Item m in items)
                    if (m.cat == "mapper" && AreaMap.ContainsKey(m.area) && !PdBool("MapperLeft" + AreaMap[m.area][1]))
                    {
                        List<Item> l;
                        if (!want.TryGetValue(m.scene, out l)) want[m.scene] = l = new List<Item>();
                        l.Add(new Item { id = "shop", idx = -1 - b.n, name = T("s" + b.n, ""), area = m.area, scene = m.scene, pos = m.pos });
                    }
            if (b.areas.Length == 1 && vendors.TryGetValue(b.areas[0], out v) && Wanted(b)
                && (b.cost <= geo || anyFare) && b.metal <= metal && !Bought(b) && InShop(b))
            {
                List<Item> l;
                if (!want.TryGetValue(v.scene, out l)) want[v.scene] = l = new List<Item>();
                l.Add(new Item { id = "shop", idx = -1 - b.n, name = T("s" + b.n, ""), area = b.areas[0], scene = v.scene, pos = v.pos });
            }
        }
        // shortest walk on the map (Dijkstra): door to door across each room, so two huge rooms can weigh more than four small ones
        float[] x = sceneXf[start];
        Vector3 h = HeroController.instance != null ? HeroController.instance.transform.position : Vector3.zero;
        Vector2 hero = new Vector2(x[0] + h.x * x[2], x[1] + h.y * x[3]);
        Dictionary<string, string> prev = null;
        string found = null; float best = float.MaxValue; Item bestIt = null; bool onWay = false;  // onWay: looking for a map on the way to the goal
        Dictionary<string, Stop[]> ride = null;  // room -> the stations of the ride that brings you there, if one does
        bool carrying = Owned(Rasher);
        var open = stops.FindAll(s => !carrying && StopOpen(s)); var tolls = stops.FindAll(s => !carrying && CanUnlock(s));
        System.Action<Dictionary<string, List<Item>>, bool> search = (goals, all) =>
        {
        prev = new Dictionary<string, string> { { start, null } };
        ride = new Dictionary<string, Stop[]>();
        var dist = new Dictionary<string, float> { { start, 0 } };
        var at = new Dictionary<string, Vector2> { { start, hero } };  // where you come into each room
        var done = new HashSet<string>();
        var queue = new SortedSet<KeyValuePair<float, string>>(new ByDistance()) { new KeyValuePair<float, string>(0, start) };
        if (all) reached = dist;
        while (true)
        {
            string sc = null; float d = float.MaxValue;
            while (sc == null && queue.Count > 0)
            {
                var next = queue.Min; queue.Remove(next);
                if (!done.Contains(next.Value)) { sc = next.Value; d = next.Key; }
            }
            if (sc == null || d >= best) break;
            done.Add(sc);
            List<Item> its;
            if (goals.TryGetValue(sc, out its))
                foreach (Item it in its)
                {
                    if (!onWay && (pinned ? it.idx != goalIdx : skipped.Contains(it.idx))) continue;
                    float t = d + Vector2.Distance(at[sc], it.pos);
                    if (it.scene != sc)  // via: through the door to its room, from where you came in
                    {
                        if (!CanPass(sc, it.scene)) continue;
                        Vector2 o = Door(sc, it.scene, at[sc]), i = Door(it.scene, sc, o);
                        t = d + Vector2.Distance(at[sc], o) + Vector2.Distance(o, i) + Vector2.Distance(i, it.pos);
                    }
                    if (it.idx <= -800000 || it.idx <= -200000 && it.idx > -300000) t += MapDetour;  // a step (boss, telescope, chime) gives nothing itself: what does goes first, unless much farther
                    if (t < best) { best = t; found = sc; bestIt = it; }
                }
            List<Exit> l;
            if (exits.TryGetValue(sc, out l))
                foreach (Exit e in l)
                {
                    if (done.Contains(e.to) || !sceneXf.ContainsKey(e.to) || !CanPass(sc, e.to)) continue;
                    Vector2 inn = Door(e.to, sc, e.pos);
                    float t = d + Vector2.Distance(at[sc], e.pos) + Vector2.Distance(e.pos, inn);
                    float old;
                    if (!dist.TryGetValue(e.to, out old) || t < old) { dist[e.to] = t; queue.Add(new KeyValuePair<float, string>(t, e.to)); prev[e.to] = sc; at[e.to] = inn; ride.Remove(e.to); }
                }
            foreach (Stop a in stops)
            {
                if (a.scene != sc) continue;
                bool toll = tolls.Contains(a);
                if (!toll && !open.Contains(a)) continue;
                foreach (Stop b in stops)
                {
                    if (b == a || b.tube != a.tube || done.Contains(b.scene) || !sceneXf.ContainsKey(b.scene)) continue;
                    if (!open.Contains(b) && !(toll && b.flag == "any")) continue;  // paying any Ventrica opens the Terminus
                    float t = d + Vector2.Distance(at[sc], a.pos) + RideCost + (toll ? TollCost : 0), old;
                    if (!dist.TryGetValue(b.scene, out old) || t < old) { dist[b.scene] = t; queue.Add(new KeyValuePair<float, string>(t, b.scene)); prev[b.scene] = sc; at[b.scene] = b.pos; ride[b.scene] = new[] { a, b }; }
                }
            }
        }
        };
        // needle upgrades, movement abilities, zones with their map and the missing maps, then the rest
        search(new Dictionary<string, List<Item>>(), true);  // no goal: finds every room you can get to
        var walk = reached;
        if (late)
        {
            anyKey = true; search(new Dictionary<string, List<Item>>(), true); anyKey = false;
            doors = new HashSet<string>(reached.Keys.Where(k => !walk.ContainsKey(k)));
            reached = walk;
        }
        search(NeedleGoals(s => walk.ContainsKey(s)), true);
        if (found == null) search(moves, true);
        if (found == null) search(want, true);
        if (found == null) search(unmapped, false);
        foreach (Item it in items)  // in the room you are in: from the shore closest to you
        {
            List<Vector2> l;
            if (it.fish == null || it.scene != start || !shores.TryGetValue(it.idx, out l)) continue;
            it.pos = l.OrderBy(v => (v - hero).sqrMagnitude).First();
            if (it.marker) it.marker.transform.localPosition = new Vector3(it.pos.x, it.pos.y, it.marker.transform.localPosition.z);
        }
        var fishing = (found == null && NeedBugs() ? items.Where(Fishing) : new Item[0]).GroupBy(i => i.scene).ToDictionary(g => g.Key, g => g.ToList());  // slow: once nothing else is left, but before Act 3
        if (found == null) search(fishing, false);
        if (found == null && !late && !pinned) { late = true; bool any = FindRoute(); late = false; return any; }
        if (found == null) search(NeedleGoals(s => walk.ContainsKey(s), true), false);  // no money for the needle: the last thing to do
        if (found == null && !anyFare && !pinned) { anyFare = true; bool any = FindRoute(); anyFare = false; return any; }  // nor for the boat, a shop or a donation
        float goalDist = best;
        if (found != null && !pinned) { goalIdx = bestIt.idx; goalLate = late; goalFare = anyFare; }  // before the maps on its way, which are only stops
        // the first zone on the way (this one, those you cross, the target's) whose map you miss: that map first, if you can get there.
        // Its own way may cross another one, so look again; each zone is tried once
        var tried = new HashSet<string>();
        while (found != null && !carrying)
        {
            var zones = new List<string>();
            for (string sc = found; sc != null; sc = prev[sc]) { string z; if (roomArea.TryGetValue(sc, out z)) zones.Insert(0, z); }
            zones.Add(bestIt.area);
            string zone = zones.Find(z => !string.IsNullOrEmpty(z) && !tried.Contains(z) && NeedMap(z));
            if (zone == null) break;
            tried.Add(zone);
            var maps = new Dictionary<string, List<Item>>();
            foreach (Item m in items)
                if (m.cat == "mapper" && m.area == zone && AreaMap.ContainsKey(zone)) maps[m.scene] = new List<Item> { m };
            Item spot = MapSpot(zone);
            if (spot != null) { if (spot.id == "map") spot.name = T("cmap", "Maps"); maps[spot.scene] = new List<Item> { spot }; }
            string f0 = found; Item i0 = bestIt; var p0 = prev; var r0 = ride;
            found = null; best = float.MaxValue; onWay = true;
            search(maps, false);
            if (found == null || best > goalDist + MapDetour) { found = f0; bestIt = i0; prev = p0; ride = r0; }
        }
        if (found == null) { DrawRoute(null, null); return false; }
        var path = new List<string>();
        for (string sc = found; sc != null; sc = prev[sc]) path.Insert(0, sc);
        var pts = new List<Vector2> { hero };
        rideText = "";
        Stop pay = null;  // the way rides from a station still closed: go and pay it first
        Item boat = null;  // the map shows one island at a time: to another one, only the way to where you leave this one
        for (int i = 0; i + 1 < path.Count; i++)
        {
            string fare;
            if (passReq.TryGetValue("bay_01>" + (path[i] == "bay_01" ? path[i + 1] : path[i]), out fare) && fare.Contains("fare:") && (path[i] == "bay_01" || path[i + 1] == "bay_01") || Island(path[i]) != Island(path[i + 1]))
            {
                string z; roomArea.TryGetValue(path[i], out z);
                var isle = Island(bestIt.scene);
                boat = new Item { id = "station", idx = -650000, name = "→ " + (isle != null ? isle.AreaNameOverride.ToString() + ": " : "") + T("n" + bestIt.id, bestIt.name), scene = path[i], area = z ?? "", pos = Door(path[i], fare != null && PdBool("UnlockedBaySubmersible") ? "bay_submersible" : path[i + 1], pts[pts.Count - 1]) };  // Boatbug is gone once you have the Seaswimmer
                path.RemoveRange(i + 1, path.Count - i - 1);
                break;
            }
            Stop[] rd;
            if (ride.TryGetValue(path[i + 1], out rd))
            {
                if (tolls.Contains(rd[0])) { pay = rd[0]; path.RemoveRange(i + 1, path.Count - i - 1); break; }
                pts.Add(rd[0].pos); pts.Add(new Vector2(float.NaN, float.NaN)); pts.Add(rd[1].pos);  // NaN: a ride between the two stations
                string z; roomArea.TryGetValue(rd[1].scene, out z);
                rideText += " · " + (rd[0].tube ? T("tube", "Ventrica") : T("cbellway", "Bellway")) + " → " + T("z" + z, z);
                continue;
            }
            pts.Add(Door(path[i], path[i + 1], pts[pts.Count - 1]));
            pts.Add(Door(path[i + 1], path[i], pts[pts.Count - 1]));  // the way in on the other side
        }
        target = boat ?? bestIt;
        if (boat != null) { }
        else if (pay != null)
        {
            string z; roomArea.TryGetValue(pay.scene, out z);
            target = new Item { id = "station", idx = -600000 - stops.IndexOf(pay), name = (pay.tube ? T("tube", "Ventrica") : T("cbellway", "Bellway")) + " (" + pay.cost + ")", scene = pay.scene, area = z ?? "", pos = pay.pos };
        }
        else if (target.scene != found)  // via: step into its room
        {
            pts.Add(Door(found, target.scene, pts[pts.Count - 1]));
            pts.Add(Door(target.scene, found, pts[pts.Count - 1]));
            path.Add(target.scene);
        }
        targetHops = 0;  // parts of one room count as that room
        for (int i = 1; i < path.Count; i++) if (RoomOf(path[i]) != RoomOf(path[i - 1])) targetHops++;
        pts.Add(target.pos);
        // where you stand is part of the key: right after a ride the game still has you far off the room, and that first line stayed
        DrawRoute(target.idx + "|" + string.Join(">", path.ToArray()) + "|" + Mathf.RoundToInt(h.x / 5) + "," + Mathf.RoundToInt(h.y / 5), pts, sceneXf[start]);
        return true;
    }

    // the exit of scene a that leads to b nearest to the last point (b's side: the exit back to a)
    string rideText = "";  // the rides on the F11 way, for the panel

    string RoomOf(string node) { int i = walled.FindIndex(w => w.Key[1] == node); return i < 0 ? node : walled[i].Key[0]; }

    Vector2 Door(string a, string b, Vector2 near)
    {
        Vector2 best = near; float d = float.MaxValue;
        List<Exit> l;
        if (exits.TryGetValue(a, out l))
            foreach (Exit e in l)
                if (e.to == b && (e.pos - near).sqrMagnitude < d) { d = (e.pos - near).sqrMagnitude; best = e.pos; }
        return best;
    }

    // The way through the room you are in, round its walls, from you to a spot of it (scene units); empty if there is none (shut).
    // Breadth first over 1-unit steps that cross no solid ground, then only the corners are kept.
    // ponytail: only this room, the one loaded; the rest are straight lines from door to door until you enter them
    static readonly RaycastHit2D[] hits = new RaycastHit2D[8];
    static bool Clear(Vector2 a, Vector2 b)
    {
        var f = new ContactFilter2D { useTriggers = false, useLayerMask = true, layerMask = 1 << 8 | 1 << 25 };  // terrain, soft terrain
        int n = Physics2D.Linecast(a, b, f, hits);
        for (int i = 0; i < n; i++) if (!hits[i].collider.usedByEffector) return false;  // with an effector: a platform you jump through
        return true;
    }
    static List<Vector2> Inside(Vector2 from, Vector2 to)
    {
        const int Max = 60000;
        var room = Rect.MinMaxRect(1, 1, GameManager.instance.sceneWidth - 1, GameManager.instance.sceneHeight - 1);  // not out by one door and in by another
        var way = new List<Vector2>();
        var prev = new Dictionary<Vector2Int, Vector2Int> { { Vector2Int.zero, Vector2Int.zero } };
        var q = new Queue<Vector2Int>(); q.Enqueue(Vector2Int.zero);
        Vector2Int near = Vector2Int.zero; float best = Vector2.Distance(from, to);
        while (q.Count > 0 && best > 1 && prev.Count < Max)
        {
            Vector2Int c = q.Dequeue();
            foreach (Vector2Int s in new[] { Vector2Int.down, Vector2Int.up, Vector2Int.left, Vector2Int.right })
            {
                Vector2Int o = c + s;
                if (prev.ContainsKey(o) || !room.Contains(from + o) || !Clear(from + c, from + o)) continue;
                prev[o] = c; q.Enqueue(o);
                float d = Vector2.Distance(from + o, to);
                if (d < best) { best = d; near = o; }
            }
        }
        if (best > 6) return way;  // a door's spot can be a little inside the wall
        var cells = new List<Vector2>();
        for (Vector2Int c = near; c != Vector2Int.zero; c = prev[c]) cells.Insert(0, from + c);
        Vector2 at = from;
        for (int i = 0; i + 1 < cells.Count; i++)
            if (!Clear(at, cells[i + 1])) { at = cells[i]; way.Add(at); }
        if (cells.Count > 0) way.Add(cells[cells.Count - 1]);
        return way;
    }

    void DrawRoute(string key, List<Vector2> pts, float[] xf = null)
    {
        if (key == routeKey && (route != null) == (key != null)) return;
        routeKey = key;
        if (route != null) Destroy(route);
        route = null;
        if (key == null || map == null || root == null) return;
        if (xf != null && HeroController.instance != null)
        {
            var o = new Vector2(xf[0], xf[1]); var k = new Vector2(xf[2], xf[3]);
            pts.InsertRange(1, Inside(HeroController.instance.transform.position, (pts[1] - o) / k).Select(p => o + p * k));
        }
        SpriteRenderer roomSr = map.GetComponentInChildren<SpriteRenderer>(true);
        route = new GameObject("Silksong100Map Route");
        route.layer = map.gameObject.layer;
        route.transform.SetParent(root.transform, false);
        if (routeDot == null) { routeDot = MakeDot(); routeRing = MakeRing(); }
        Sprite dot = routeDot;
        Color c = new Color(1f, 0.92f, 0.45f, 0.95f);
        for (int i = 0; i + 1 < pts.Count; i++)
        {
            if (float.IsNaN(pts[i].x)) continue;
            bool rideLeg = float.IsNaN(pts[i + 1].x);  // station, NaN, station: blue, sparser, a ring on each
            Vector2 to = rideLeg ? pts[i + 2] : pts[i + 1];
            Color col = rideLeg ? new Color(0.45f, 0.8f, 1f, 0.95f) : c;
            if (rideLeg)
                foreach (Vector2 s in new[] { pts[i], to })
                {
                    GameObject st = Sprite(route.transform, "station", routeRing, col, roomSr, 102);
                    st.transform.localPosition = new Vector3(s.x, s.y, -0.6f);
                    st.transform.localScale = Vector3.one * DotSize * 2.6f;
                }
            float len = Vector2.Distance(pts[i], to);
            for (float t = 0; t < len; t += rideLeg ? 0.6f : 0.22f)
            {
                GameObject d = Sprite(route.transform, "dot", dot, col, roomSr, 99);
                Vector2 p = Vector2.Lerp(pts[i], to, t / len);
                d.transform.localPosition = new Vector3(p.x, p.y, -0.4f);
                d.transform.localScale = Vector3.one * 0.12f;
            }
        }
        GameObject ring = Sprite(route.transform, "target", routeRing, c, roomSr, 102);
        ring.transform.localPosition = new Vector3(pts[pts.Count - 1].x, pts[pts.Count - 1].y, -0.6f);
        ring.transform.localScale = Vector3.one * DotSize * 2.6f;
    }

    // The islands are drawn on top of each other, so the game shows only the one you are on (none from the mainland): same for our markers
    readonly Dictionary<string, GameMapIsolatedSceneGroup> islands = new Dictionary<string, GameMapIsolatedSceneGroup>(System.StringComparer.OrdinalIgnoreCase);
    GameMapIsolatedSceneGroup here;
    GameMapIsolatedSceneGroup Island(string room) { GameMapIsolatedSceneGroup g; return room != null && islands.TryGetValue(RoomOf(room), out g) ? g : null; }

    // On the map only while you lack it and its room is on your map (F10: any room).
    bool Pending(Item it)
    {
        if (it.fish != null && !Owned("Linecaster")) return false;
        // gates, locks, what is needed for the % and the objectives of wishes in progress (many give what counts): kept
        if (only107 && !it.counts && it.need == null && it.cat != "gate" && it.cat != "lock" && !activeItems.Contains(it.idx) && !(it.fish != null && it == target)) return false;
        return !Collected(it) && (showUnmapped || string.IsNullOrEmpty(it.room) || mapped == null || mapped.Contains(it.room));
    }

    // Extras (F7) show only with F7, except the objectives of a wish in progress.
    bool Visible(Item it)
    {
        if (Island(string.IsNullOrEmpty(it.room) ? it.scene : it.room) != here) return false;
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
                    continue;  // (the Druid's other 4 mossberries give Druid's Eyes: same 1% as his Druid's Eye)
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
        islands.Clear();
        foreach (var g in map.GetComponentsInChildren<GameMapIsolatedSceneGroup>(true))
            foreach (var r in g.GetComponentsInChildren<GameMapScene>(true)) islands[r.name] = g;
        if (!map.IsOnIslandMap(out here)) here = null;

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

    // a fishing spot shows a reelbug you still lack: the likeliest your lures can catch
    void FishIcon(Item it)
    {
        Transform ic = it.marker.transform.Find("icon");
        string[] f = System.Array.Find(it.fish, b => !Owned(b[0]) && (b[2] == "0" || b[2] == "1" && PdBool("hasLavaLure"))) ?? System.Array.Find(it.fish, b => !Owned(b[0]));
        if (ic == null || f == null) return;
        SavedItem s; Sprite sp = null;
        if (savedItems != null && savedItems.TryGetValue(f[0], out s)) try { sp = s.GetPopupIcon(); } catch { }
        if (sp == null) sp = Png(f[0]);
        var sr = ic.GetComponent<SpriteRenderer>();
        if (sp == null || sr.sprite == sp) return;
        sr.sprite = sp;
        ic.localScale = Vector3.one * (IconSize / DotSize / Mathf.Max(sp.bounds.size.x, sp.bounds.size.y));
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

    // Saltservant Scratch wants 36 different reelbugs for the key to the Deep Pearl: a spot with one you lack, for the lures you have
    // (at 12% or more: every one has such a spot, so you don't wait for the rare ones)
    bool Fishing(Item it)
    {
        return it.fish != null && CanReach(it)
            && System.Array.Exists(it.fish, f => int.Parse(f[1]) >= 12 && (f[2] == "0" || f[2] == "1" && PdBool("hasLavaLure")) && !Owned(f[0]));
    }
    readonly Dictionary<int, List<Vector2>> shores = new Dictionary<int, List<Vector2>>();
    bool NeedBugs()
    {
        return Owned("Linecaster") && !PdBool("BayMansionAttendantGaveKey") && !Met("bugs:36") && items.Exists(i => i.counts && System.Array.IndexOf(i.req, "pre:BayMansionAttendantGaveKey") >= 0 && !Collected(i));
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
        // the Slab's locks open with their own key (A, B, C): picked up = open (its inventory name is not "Slab Key A")
        if (it.cat == "lock" && it.name.StartsWith("Slab Key")) { Item k = items.Find(i => i.cat == "key" && i.name == it.name); return k != null && Collected(k); }
        if (it.cat == "misc" && it.icon == "Mossberry" && string.IsNullOrEmpty(it.keyId)) return AknidBerriesTaken();
        // Loddie's Tool Pouch saves no flag of its own: won his first pin challenge, or more pouches than the shop, Nuu's wish and Mooshka gave
        if (it.cat == "misc" && it.icon == "Tool Pouch Pickup" && it.scene == "bone_12")
        {
            PlayerData pd = PlayerData.instance;
            if (pd == null) return false;
            int others = (pd.GetBool("PurchasedBelltownToolPouch") ? 1 : 0) + (pd.GetBool("PurchasedPilgrimsRestToolPouch") ? 1 : 0);
            try { if (pd.QuestCompletionData.GetData("Journal").IsCompleted) others++; } catch { }
            if (GateOpen("Aqueduct_05/Caravan Troupe Leader Fleatopia NPC")) others++;  // Mooshka's
            return pd.GetInt("pinGalleriesCompleted") > 0 || pd.GetInt("ToolPouchUpgrades") > others;
        }
        if (!string.IsNullOrEmpty(it.keyId) && GateOpen(it.keyScene + "/" + it.keyId)) return true;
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

    // rosaries, loose and in the strings you carry: broken from the inventory for what each holds (the game's items)
    static readonly Dictionary<string, int> Strings = new Dictionary<string, int> {
        { "Rosary_Set_Frayed", 30 }, { "Rosary_Set_Small", 60 }, { "Rosary_Set_Medium", 120 }, { "Rosary_Set_Large", 220 }, { "Rosary_Set_Huge_White", 340 }, { "Rosary_Set_Huge_Pearl", 480 } };
    static int Money()
    {
        PlayerData pd = PlayerData.instance;
        if (pd == null) return 0;
        int sum = pd.geo;
        foreach (var s in Strings) try { sum += pd.Collectables.GetData(s.Key).Amount * s.Value; } catch { }
        return sum;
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
    // the vendor offers it already, as the game checks it
    bool InShop(Buy b) { return System.Array.TrueForAll(b.need, Met); }

    // on sale and needed: what counts, Craftmetal, the Architect's Key, Memory Lockets for Eva, a Simple Key when a door is all that is left
    bool Wanted(Buy b)
    {
        if (Counts(b) || b.cat == "craftmetal") return true;
        if (b.cat == "locket") return !PdBool("HasBoundCrestUpgrader") && !Met("slots:32");
        if (b.cat == "archkey") return items.Exists(i => i.counts && !Collected(i) && System.Array.IndexOf(i.req, "own:" + b.tools[0]) >= 0);
        return b.cat == "simplekey" && late && Keys() == 0 && doors != null 
            && (items.Exists(i => i.counts && !Collected(i) && CanReach(i) && doors.Contains(i.scene)) || bosses.Any(kv => doors.Contains(kv.Value.scene) && StepWanted(kv.Key, kv.Value)));  // (or a step: the telescope that finds the Manor)
    }
    // a step still to do that opens something that counts
    // (Sherma: his wish, which gives a Spool Fragment, only comes once you have met him in Songclave)
    bool StepWanted(string flag, Item b)
    {
        return !Met(flag) && CanReach(b) && (System.Array.Exists(b.req, r => r.StartsWith("story:")) || System.Array.IndexOf(b.req, "late:") >= 0 && flag != "blackThreadWorld" || flag == "metShermaEnclave" || Opens(flag).Exists(it => (it.counts || it.need != null) && !Collected(it)));
    }
    readonly Dictionary<string, List<Item>> opens = new Dictionary<string, List<Item>>();
    List<Item> Opens(string flag)  // never changes: looked up once
    {
        List<Item> l;
        if (!opens.TryGetValue(flag, out l)) { string pre = "pre:" + flag, step = "step:" + flag; opens[flag] = l = items.FindAll(it => System.Array.Exists(it.req, r => r == flag || r == pre || r == step)); }
        return l;
    }
    HashSet<string> doors;  // rooms only a Simple Key stands before

    // a donation: only with what it asks for in hand (rosaries in strings too)
    bool CanPay(FullQuestBase q)
    {
        return !q.IsDonateType || anyFare || q.CanComplete || q.Targets.All(t => t.Counter != null && (t.Counter.name.StartsWith("Rosary") ? Money() : PlayerData.instance.ShellShards) >= t.Count);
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
        foreach (Buy b in buys) if (System.Array.IndexOf(b.areas, area) >= 0 && !Bought(b) && (!only107 || Wanted(b))) shop.Add(b);

        GUILayout.BeginArea(new Rect(20, 20, Screen.width * 0.4f, Screen.height * 0.7f), panel);
        GUILayout.Label("<b>" + T("pending", "{x} ({n})").Replace("{x}", T("z" + area, area)).Replace("{n}", pending.Count.ToString()) + "</b>\n<size=" + (style.fontSize * 4 / 5) + "><i>" +
                        (showUnmapped ? T("f10on", "F10: on") : T("f10off", "F10: off")).Replace("F10", kUnmapped.ToString()) + "\n" +
                        (only107 ? T("only107on", "F11: on") : T("only107off", "F11: off")).Replace("F11", kOnly107.ToString()) + " · PgUp / PgDn</i></size>" +
                        (only107 && target != null ? "\n<b>" + T("next", "Next: {x} ({n})").Replace("{x}", T("n" + target.id, target.name) + " · " + T("z" + target.area, target.area)).Replace("{n}", targetHops.ToString()) + rideText + "</b>" : only107 && percent < 107 ? Stuck() : "") +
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
        foreach (Buy b in shop) GUILayout.Label(T("s" + b.n, "") + (Wanted(b) ? "" : NoPct()) + (InShop(b) || T("sn" + b.n, "") == "" ? "" : " — <i>" + T("sn" + b.n, "") + "</i>"), style);
        if (active.Count > 0) GUILayout.Label("\n<b>" + T("wishes", "Wishes ({n})").Replace("{n}", active.Count.ToString()) + "</b>", style);
        foreach (Wish w in active)
            GUILayout.Label("<b>" + T("q" + w.n, w.steps[w.steps.Length - 1]) + "</b>\n    " + T("qh" + w.n, ""), style);
        GUILayout.EndScrollView();
        GUILayout.Label(kofi, style);
        GUILayout.EndArea();
    }

    // shop items for the %: mask shards, spool fragments, tools, crafting kit and tool pouch upgrades (not lockets, craftmetal, relics)
    static bool Counts(Buy b) { return b.cat == "mask" || b.cat == "spool" || b.cat == "tool" || b.cat == "kit" || b.cat == "pouch"; }
    // F11 has nowhere to send you: say what is left all the same
    string Stuck()
    {
        var left = items.Where(i => i.counts && !Collected(i)).Select(i => T("n" + i.id, i.name) + " · " + T("z" + i.area, i.area))
            .Concat(buys.Where(b => Counts(b) && !Bought(b)).Select(b => T("s" + b.n, ""))).Distinct().ToList();
        return left.Count == 0 ? "" : "\n<b>" + T("stuck", "Nothing within reach right now. Left") + ":</b> " + string.Join("; ", left.Take(8).ToArray()) + (left.Count > 8 ? "… (+" + (left.Count - 8) + ")" : "");
    }
    string NoPct() { return " <size=" + (style.fontSize * 4 / 5) + "><i><color=#9a9a9a>(" + T("no107", "does not count for the %") + ")</color></i></size>"; }

    // Logs where the map, a known room, a marker and the cameras are.
    void Diag()
    {
        if (map == null || root == null) { Debug.Log("[Silksong100Map] diag: no map"); return; }
        Transform t = map.transform;
        int hidden = 0, icons = 0;
        foreach (Item it in items) { if (it.marker && !it.marker.activeSelf) hidden++; if (it.marker && it.marker.transform.childCount > 0) icons++; }
        Debug.Log("[Silksong100Map] lang=" + T("pending", "?"));
        if (PlayerData.instance != null) Debug.Log("[Silksong100Map] rosaries=" + PlayerData.instance.geo + " with strings=" + Money() + " craftmetal=" + Metal() + " refresh=" + refreshMs.ToString("0") + "ms mapOpen=" + MapOpen());
        Debug.Log("[Silksong100Map] F11 target=" + (target != null ? target.name + " | " + target.scene + " | hops=" + targetHops + rideText : "none: " + Stuck()));
        // what is still missing and why the guide skips it: requirements, or no way to its room
        foreach (Item it in items)
            if ((it.counts || it.need != null) && it.cat != "gate" && it.cat != "lock" && !Collected(it))
                Debug.Log("[Silksong100Map] want " + it.name + " | " + it.scene + " | reach=" + CanReach(it) + " | room=" + (reached != null && reached.ContainsKey(it.scene))
                          + " | visited=" + (visited != null && visited.Contains(it.scene)));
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

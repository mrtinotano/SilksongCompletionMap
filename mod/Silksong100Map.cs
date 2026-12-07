// Silksong 100% Map — BepInEx 5 plugin.
// Draws a coloured dot for every 100% collectible on the in-game map (inventory map pane).
// F6: show / hide markers. F7: toggle "100% only" vs every category (benches, rosaries...). F8: log diagnostics.
using System.Collections.Generic;
using System.IO;
using BepInEx;
using UnityEngine;

[BepInPlugin("mrtinotano.silksong100map", "Silksong 100% Map", "1.0.0")]
public class Silksong100Map : BaseUnityPlugin
{
    struct Item { public string cat, name; public Vector2 pos; }

    static readonly Dictionary<string, Color> Colors = new Dictionary<string, Color> {
        {"mask", Hex(0xff5d73)}, {"spool", Hex(0xf0e6ff)}, {"flea", Hex(0xffb347)}, {"tool", Hex(0x4fc3f7)},
        {"crest", Hex(0xc792ea)}, {"ability", Hex(0xffd54f)}, {"silkheart", Hex(0xe53935)}, {"locket", Hex(0x80cbc4)},
        {"relic", Hex(0xa1887f)}, {"memento", Hex(0xf48fb1)}, {"map", Hex(0xaed581)}, {"craftmetal", Hex(0x90a4ae)},
        {"paleoil", Hex(0xfff59d)}, {"key", Hex(0xffcc80)},
    };
    // Categories hidden unless F7 is pressed (not needed for 100%).
    static readonly HashSet<string> Extra = new HashSet<string> { "bench", "rosary", "shards", "bellway", "mapper", "misc" };

    readonly List<Item> items = new List<Item>();
    GameMap map;
    GameObject root;
    bool show = true, showExtra;
    float nextSearch;

    void Awake()
    {
        string path = Path.Combine(Path.GetDirectoryName(typeof(Silksong100Map).Assembly.Location), "items.tsv");
        foreach (string line in File.ReadAllLines(path))
        {
            string[] p = line.Split('\t');
            if (p.Length < 4) continue;
            items.Add(new Item {
                cat = p[0], name = p[3],
                pos = new Vector2(float.Parse(p[1], System.Globalization.CultureInfo.InvariantCulture),
                                  float.Parse(p[2], System.Globalization.CultureInfo.InvariantCulture))
            });
        }
        Debug.Log("[Silksong100Map] loaded " + items.Count + " markers");
    }

    void Update()
    {
        if (Input.GetKeyDown(KeyCode.F6)) { show = !show; if (root) root.SetActive(show); }
        if (Input.GetKeyDown(KeyCode.F8)) Diag();
        if (Input.GetKeyDown(KeyCode.F7)) { showExtra = !showExtra; if (root) Destroy(root); root = null; }

        // The map is spawned lazily by the inventory; look for it at most twice a second.
        if (map == null && Time.unscaledTime > nextSearch)
        {
            nextSearch = Time.unscaledTime + 0.5f;
            map = FindAnyObjectByType<GameMap>(FindObjectsInactive.Include);
            root = null;
        }
        if (map != null && root == null) Build();
    }

    void Build()
    {
        // Use the room sprites' layer/sorting so the map camera renders our dots on top of them.
        SpriteRenderer roomSr = map.GetComponentInChildren<SpriteRenderer>(true);
        root = new GameObject("Silksong100Map Markers");
        root.layer = map.gameObject.layer;
        root.transform.SetParent(map.transform, false);
        root.SetActive(show);
        Sprite dot = MakeDot();

        foreach (Item it in items)
        {
            if (!showExtra && Extra.Contains(it.cat)) continue;
            var go = new GameObject(it.cat + ": " + it.name);
            go.layer = root.layer;
            go.transform.SetParent(root.transform, false);
            go.transform.localPosition = new Vector3(it.pos.x, it.pos.y, -0.5f);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = dot;
            Color c;
            sr.color = Colors.TryGetValue(it.cat, out c) ? c : Color.gray;
            if (roomSr != null) { sr.sortingLayerID = roomSr.sortingLayerID; sr.sortingOrder = roomSr.sortingOrder + 100; }
        }
    }

    // Logs where the map, a known room, a marker and the cameras are (F8 repeats it).
    void Diag()
    {
        if (map == null || root == null) { Debug.Log("[Silksong100Map] diag: no map"); return; }
        Transform t = map.transform;
        Debug.Log("[Silksong100Map] map=" + t.name + " active=" + map.gameObject.activeInHierarchy + " layer=" + map.gameObject.layer +
                  " pos=" + t.position.ToString("F3") + " lossy=" + t.lossyScale.ToString("F3") + " children=" + t.childCount + " markers=" + root.transform.childCount);
        foreach (SpriteRenderer s in map.GetComponentsInChildren<SpriteRenderer>(true))
            if (s.name == "Song_02" || s.name == "Bone_01")
                Debug.Log("[Silksong100Map] room " + s.name + " local=" + t.InverseTransformPoint(s.transform.position).ToString("F3") +
                          " bounds=" + s.bounds.ToString("F3") + " sortL=" + s.sortingLayerName + " order=" + s.sortingOrder + " layer=" + s.gameObject.layer + " enabled=" + s.enabled);
        if (root.transform.childCount > 0)
        {
            Transform m = root.transform.GetChild(0);
            Debug.Log("[Silksong100Map] marker0 " + m.name + " world=" + m.position.ToString("F3") + " active=" + m.gameObject.activeInHierarchy);
        }
        foreach (Camera c in Camera.allCameras)
            Debug.Log("[Silksong100Map] cam " + c.name + " ortho=" + c.orthographic + " size=" + c.orthographicSize + " pos=" + c.transform.position.ToString("F3") +
                      " near=" + c.nearClipPlane + " far=" + c.farClipPlane + " seesMapLayer=" + ((c.cullingMask & (1 << map.gameObject.layer)) != 0));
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
        return Sprite.Create(tex, new Rect(0, 0, n, n), new Vector2(0.5f, 0.5f), n / 0.35f); // ~0.35 map units wide
    }

    static Color Hex(int rgb) { return new Color((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f); }
}

"""Build a Nuraghe v0.3 demo: pre-rendered stills from the film's Blender scene (viz3d_prototype/blender/anim_v3.py).

anim_v3.py is used unmodified: its source is executed without its last line (main_v3()), so every helper, material,
light, sky and render setting is the film's own. This script then builds the site scene once (segment S data) and
renders a list of fixed-camera shots (tower build stages, quarries, title), one image at a time.

  blender -b -t 6 -P game_render.py -- --shots shots.json --outdir DIR [--only a,b] [--scale 0.5] [--samples 64]

Per shot: film time t (the tower shows every block placed by t, as in the film), people/sledges/levers from the
film frame nearest to t, a fixed camera, and visibility switches (FOR SHOW walls only on the title; the boulder
field only on the far-quarry shot). Manifest lines are appended to DIR/manifest.jsonl.
"""
import json, math, os, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))   # the project root
ANIM = os.path.join(ROOT, "viz3d_prototype", "blender", "anim_v3.py")
argv = sys.argv[sys.argv.index("--") + 1:]
import argparse
ap = argparse.ArgumentParser()
ap.add_argument("--shots", required=True)
ap.add_argument("--outdir", required=True)
ap.add_argument("--only", default="")
ap.add_argument("--scale", type=float, default=1.0, help="resolution scale (previews)")
ap.add_argument("--samples", type=int, default=0, help="override samples (previews)")
ap.add_argument("--budget", type=float, default=3000.0)
G = ap.parse_args(argv)
SHOTS = json.load(open(G.shots))
if G.only:
    keep_ = set(G.only.split(","))
    SHOTS = [s for s in SHOTS if s["name"] in keep_]
os.makedirs(G.outdir, exist_ok=True)

# the film script reads its own arguments from sys.argv: segment S, first frame only (camera placeholder)
sys.argv = [sys.argv[0], "--", "--seg", "S", "--frames", "0", "--samples", "64", "--w", "960", "--h", "1080"]
src = open(ANIM).read()
tail = "\nmain_v3()\n"
assert src.rstrip().endswith("main_v3()")
src = src.rstrip()[: -len("main_v3()")]
NS = {"__file__": ANIM, "__name__": "anim_v3_game"}
exec(compile(src, ANIM, "exec"), NS)

np = NS["np"]; bpy = NS["bpy"]; SC = NS["SC"]; INFO = NS["INFO"]; ST = NS["ST"]; DATA = NS["DATA"]
log = NS["log"]
T_START = time.time()

# ---------------------------------------------------------------- film time for a game progress
tp, tw = ST["blk_tp"], ST["blk_tower"]
KEEP = np.sort(tp[tw == 0]); LAT = np.sort(tp[tw != 0])


def t_for(level, p):
    """Film time at which the game's progress p is reached. Level 1: the keep. Level 2: the game builds the central
    tower in the first third, then both laterals together (as the film: keep first, then the laterals)."""
    if level == 1 or p <= 1 / 3 + 1e-9:
        f = p if level == 1 else p * 3
        if f <= 0:
            return 0.0
        return float(KEEP[min(len(KEEP) - 1, int(math.ceil(f * len(KEEP))) - 1)])
    f = min(1.0, (p - 1 / 3) * 1.5)
    return float(LAT[min(len(LAT) - 1, int(math.ceil(f * len(LAT))) - 1)])


FILM_CAMS = np.load(os.path.join(DATA, "S", "cams.npy"))
PH = json.load(open(os.path.join(DATA, "index.json")))["S"]["phases"]
SITE_FR = [i for i, p in enumerate(PH) if p in ("establish", "site", "site2", "site3", "hold")]


def nearest_frame(t):
    i = min(SITE_FR, key=lambda k: abs(FILM_CAMS[k, 7] - t))
    return i


for s in SHOTS:
    if "t" not in s:
        s["t"] = t_for(s.get("level", 1), s.get("p", 0.0))
    if "frame" not in s:
        s["frame"] = nearest_frame(s["t"])

# grass tufts are scattered near low cameras: the film's cameras plus ours
extra = np.array([[*s["cam_c"], *s["cam_e"], s["fov"], s["t"]] for s in SHOTS], float)
NS["CAMS"] = np.vstack([FILM_CAMS, extra])


# ---------------------------------------------------------------- scene (as main_v3, once)
def build_scene():
    collection, stone_material, simple_material = NS["collection"], NS["stone_material"], NS["simple_material"]
    main_c = collection("scene"); dyn_c = collection("dynamic")
    NS["SCRATCH"] = bpy.data.collections.new("scratch")
    hidden = collection("assets_hidden", hide=True)
    tint = (1.0, 0.98, 0.93)
    STONE = NS["STONE"]
    M = {}
    M["stone"] = stone_material("stone", STONE, tint)
    M["core"] = stone_material("core", STONE, tuple(x * 0.7 for x in tint), scale=1.6, bump=1.5, rough_core=True)
    M["far"] = stone_material("far_stone", STONE, tint, scale=0.2)
    M["ter"] = NS["terrain_material"]()
    M["wood"] = simple_material("wood", (0.56, 0.42, 0.28), 0.75, tex="bark_brown_02", tex_scale=2.0, tex_mix=0.8, bump=0.5)
    M["rope"] = simple_material("rope", (0.55, 0.46, 0.32), 0.9, tex="hessian_230", tex_scale=12.0, tex_mix=0.6)
    m_cloth = simple_material("cloth", (1, 1, 1), 0.95, tex="rough_linen", tex_scale=3.0, sheen=0.4, attr_col="cloth", tex_mix=0.45, bump=0.2)
    m_skin = NS["skin_material"]()
    m_hair = simple_material("hair", (1, 1, 1), 0.6, attr_col="cloth", sheen=0.3)
    m_leather = simple_material("leather", (1, 1, 1), 0.7, attr_col="cloth")
    M["hide"] = simple_material("hide", (1, 1, 1), 0.8, tex="hessian_230", tex_scale=6.0, attr_col="cloth", sheen=0.1, tex_mix=0.08, bump=0.05)
    M["horn"] = simple_material("horn", (0.75, 0.70, 0.60), 0.45)
    M["people"] = [m_skin, m_cloth, m_hair, m_leather, M["wood"]]
    log("tower")
    tower = NS["Tower"](main_c, M["stone"], M["core"])
    tower.prepare(max(s["t"] for s in SHOTS))
    MB = NS["MB"]; RNG = NS["RNG"]
    mb = MB()
    NS["stable_rocks"](mb, ST["out_C"], ST["out_R"], ST["out_S"], np.repeat(RNG.uniform(0.75, 0.95, (len(ST["out_C"]), 1)), 3, 1))
    mb.build("outcrop", main_c, [M["stone"]])
    NS["build_debris"](main_c, M["stone"])
    NS["VILL"] = np.load(os.path.join(DATA, "village.npz"))
    NS["FS"] = NS["for_show_layout"]()
    M["thatch"] = NS["thatch_material"](); M["smoke"] = NS["smoke_material"](); M["crop"] = NS["crop_material"]()
    before = set(bpy.data.objects.keys())
    NS["build_for_show"](main_c, M)
    walls = [bpy.data.objects[n] for n in set(bpy.data.objects.keys()) - before
             if n.startswith(("walls_for_show", "curtain_top", "turret_top"))]
    ter = NS["build_terrain_v3"](main_c, M["ter"])
    cols = NS["import_vegetation"](hidden)
    A = NS["A"]; TERR = NS["TERR"]; scatter = NS["scatter"]
    if TERR["gdens"].max() > 0:
        scatter(ter, cols["grass"], "gdens", A.grass_density, (0.9, 1.6), seed=1, name="grass_scatter")
        scatter(ter, cols["groundplants"], "gdens", 0.25, (0.6, 1.2), seed=4, name="plants_scatter")
    scatter(ter, cols["shrubs"], "sdens", 0.08, (1.2, 3.0), seed=2, name="shrub_scatter", align=0.05)
    scatter(ter, cols["trees"], "sdens", 0.0035, (0.8, 1.5), seed=6, name="tree_scatter", align=0.05)
    boulders = build_boulder_field(main_c, M)
    NS["setup_world_light_camera"]()
    SC.camera.data.clip_start = 0.1; SC.camera.data.clip_end = 12000
    NS["render_settings"]()
    SC.render.use_persistent_data = True
    SC.cycles.adaptive_threshold = 0.05
    SC.cycles.max_bounces = 3; SC.cycles.diffuse_bounces = 2; SC.cycles.glossy_bounces = 1
    SC.cycles.transparent_max_bounces = A.transp
    SC.cycles.denoising_prefilter = "ACCURATE"
    SC.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    log("scene ready; objects", len(bpy.data.objects), "walls", [w.name for w in walls])
    ph = {}
    for nm in NS["DYN_NAMES"]:
        ob = bpy.data.objects.new(nm, bpy.data.meshes.new(nm + "_empty")); dyn_c.objects.link(ob)
        ph[nm] = ob
    return M, tower, walls, boulders, dyn_c, ph


FAR_C = None


def build_boulder_field(coll, M):
    """Far quarry (game: boulder field 1 km away; model scenario S1a 'scree'): loose rounded boulders on the
    hillside, partly sunk, FOR SHOW shapes with the film's rough-stone templates and stone material."""
    global FAR_C
    q = np.array(INFO["q"]); v = np.array(INFO["v"]); u = np.array(INFO["u"])
    FAR_C = q + v * 95.0 + u * 40.0
    r = np.random.default_rng(41)
    n = 170
    ang = r.uniform(0, 2 * np.pi, n); rad = np.abs(r.normal(0, 13.0, n)) + r.uniform(0, 3, n)
    P = FAR_C[None] + np.c_[rad * np.cos(ang) * 1.4, rad * np.sin(ang)]
    sz = r.lognormal(np.log(1.3), 0.45, n)
    S = np.c_[sz * r.uniform(0.9, 1.4, n), sz * r.uniform(0.8, 1.2, n), sz * r.uniform(0.55, 0.85, n)]
    S = np.clip(S, 0.25, 3.2)
    z = NS["ground"](P[:, 0], P[:, 1]) + S[:, 2] * 0.22
    rz, rx, ry = NS["rz"], NS["rx"], NS["ry"]
    R = np.stack([rz(a) @ rx(r.normal(0, 0.25)) @ ry(r.normal(0, 0.25)) for a in r.uniform(0, 6.3, n)])
    mb = NS["MB"]()
    NS["stable_rocks"](mb, np.c_[P, z], R, S, np.repeat(r.uniform(0.7, 0.98, (n, 1)), 3, 1))
    ob = mb.build("boulder_field", coll, [M["stone"]])
    ob.hide_render = True
    return [ob]


def frame_data(s):
    """Film frame nearest to the shot's time; optional move of the quarry crew to the boulder field."""
    fr = dict(np.load(os.path.join(DATA, "S", f"f{s['frame']:04d}.npz"), allow_pickle=True))
    fr["t"] = np.float64(s["t"])
    if s.get("drop_far_from"):
        cx, cy, rr = s["drop_far_from"]
        kb = np.hypot(fr["box_C"][:, 0] - cx, fr["box_C"][:, 1] - cy) < rr
        kp = np.hypot(fr["ppl_feet"][:, 0] - cx, fr["ppl_feet"][:, 1] - cy) < rr
        for k in [k for k in fr if k.startswith("box_")]:
            fr[k] = fr[k][kb]
        for k in [k for k in fr if k.startswith("ppl_")]:
            fr[k] = fr[k][kp]
    if s.get("move_to_far"):
        q = np.array(INFO["q"]); d = FAR_C - q
        ground = NS["ground"]
        for key in ("box_C", "ppl_feet"):
            P = fr[key].copy()
            near = np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) < 40
            z0 = ground(P[near, 0], P[near, 1])
            P[near, :2] += d[None]
            P[near, 2] += ground(P[near, 0], P[near, 1]) - z0
            fr[key] = P
    return fr


def main():
    M, tower, walls, boulders, dyn_c, ph = build_scene()
    man = open(os.path.join(G.outdir, "manifest.jsonl"), "a")
    for s in SHOTS:
        if time.time() - T_START > G.budget:
            log("budget reached"); break
        out = os.path.join(G.outdir, s["name"] + ".png")
        if os.path.exists(out) and G.scale == 1.0:
            log("exists", out); continue
        tf = time.time()
        parts = {}
        tower.update(float(s["t"]), parts)
        NS["build_frame"](frame_data(s), M, dyn_c, parts)
        NS["swap_meshes"](ph, parts)
        for w in walls:
            w.hide_render = not s.get("walls", False)
        for b in boulders:
            b.hide_render = not s.get("boulders", False)
        NS["set_camera"](SC.camera, s["cam_c"], s["cam_e"], float(s["fov"]))
        SC.render.resolution_x = int(round(s["w"] * G.scale)); SC.render.resolution_y = int(round(s["h"] * G.scale))
        spp = G.samples or s.get("samples", 64)
        SC.cycles.samples = spp
        SC.render.filepath = out
        tb = time.time()
        bpy.ops.render.render(write_still=True)
        tr_ = time.time() - tb
        log(f"shot {s['name']} t={s['t']:.0f} frame={s['frame']} build {tb - tf:.1f}s render {tr_:.1f}s")
        if G.scale == 1.0:
            man.write(json.dumps(dict(name=s["name"], file=os.path.basename(out), scene=os.path.relpath(ANIM, ROOT),
                                      data="viz3d_prototype/blender/data/v3 (segment S)", film_frame=s["frame"], film_t=round(s["t"], 1),
                                      level=s.get("level"), p=s.get("p"), camera=dict(target=s["cam_c"], eye=s["cam_e"], fov_v=s["fov"]),
                                      w=s["w"], h=s["h"], samples=spp, device="CPU", threads=bpy.context.scene.render.threads,
                                      render_s=round(tr_, 1), setup_s=round(tb - tf, 1))) + "\n")
            man.flush()
    log("total", f"{time.time() - T_START:.0f}s")


main()

"""Writes shots.json for game_render.py (cameras and build stages of the v0.3 demo stills).
  viz3d_prototype/.venv/bin/python -B make_shots.py [--tower-az 300 --tower-dist 58 --tower-h 24 ...]"""
import argparse, json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "..", "viz3d_prototype", "blender", "data", "v3")
ap = argparse.ArgumentParser()
ap.add_argument("--tower-az", type=float, default=300.0)
ap.add_argument("--tower-dist", type=float, default=52.0)
ap.add_argument("--tower-h", type=float, default=24.0)
ap.add_argument("--tower-fov", type=float, default=40.0)
ap.add_argument("--tower-tgt", default="5,-3,5")
ap.add_argument("--title-az", type=float, default=290.0)
ap.add_argument("--title-dist", type=float, default=62.0)
ap.add_argument("--title-h", type=float, default=5.0)
ap.add_argument("--title-fov", type=float, default=46.0)
ap.add_argument("--out", default=os.path.join(HERE, "shots.json"))
a = ap.parse_args()
ST = np.load(os.path.join(DATA, "static.npz"))
INFO = json.load(open(os.path.join(DATA, "static.json")))
TAX, TAY, TZ = ST["ter_ax"], ST["ter_ay"], ST["ter_Z"]


def ground(x, y):
    ix = int(np.clip(np.searchsorted(TAX, x) - 1, 0, len(TAX) - 2)); iy = int(np.clip(np.searchsorted(TAY, y) - 1, 0, len(TAY) - 2))
    fx = (x - TAX[ix]) / (TAX[ix + 1] - TAX[ix]); fy = (y - TAY[iy]) / (TAY[iy + 1] - TAY[iy])
    return float((TZ[iy, ix] * (1 - fx) + TZ[iy, ix + 1] * fx) * (1 - fy) + (TZ[iy + 1, ix] * (1 - fx) + TZ[iy + 1, ix + 1] * fx) * fy)


def orbit(c, az, dist, h, base=None):
    """Camera at azimuth az (deg, maths convention), dist m from c, h m above max(local ground, base)."""
    x = c[0] + dist * math.cos(math.radians(az)); y = c[1] + dist * math.sin(math.radians(az))
    g = ground(x, y)
    return [x, y, (g if base is None else max(g, base)) + h]


shots = []
tc = [float(v) for v in a.tower_tgt.split(",")]
te = orbit(tc, a.tower_az, a.tower_dist, a.tower_h, base=0.0)
lat_r = 6.0
L1 = [0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0]
for p in L1:
    shots.append(dict(name=f"tower_l1_{int(round(p * 1000)):04d}", level=1, p=p, cam_c=tc, cam_e=te, fov=a.tower_fov,
                      w=960, h=1080, samples=64))
# level 2: the central tower stages are the level-1 images (p_L2 = p_L1 / 3); the laterals rise after 1/3
for f in [0.2, 0.4, 0.6, 0.8, 1.0]:
    p = 1 / 3 + f / 1.5
    shots.append(dict(name=f"tower_l2_lat{int(round(f * 100)):03d}", level=2, p=p, cam_c=tc, cam_e=te, fov=a.tower_fov,
                      w=960, h=1080, samples=64))
# near quarry = the film's own quarry shot (jointed bedrock outcrop), frame 470
f = np.load(os.path.join(DATA, "S", "f0470.npz"), allow_pickle=True)
qc, qe = [float(v) for v in f["cam_c"]], [float(v) for v in f["cam_e"]]
shots.append(dict(name="quarry_near", t=float(f["t"]), frame=470, cam_c=qc, cam_e=qe, fov=float(f["fov"]), w=1080, h=608, samples=64))
# far quarry: boulder field (position as in game_render.build_boulder_field), same crew moved there
q = np.array(INFO["q"]); u = np.array(INFO["u"]); v = np.array(INFO["v"])
far = q + v * 95.0 + u * 40.0
fc = [far[0] + 2.0, far[1], ground(far[0] + 2, far[1]) + 1.5]
fe = orbit(fc, 215.0, 24.0, 8.0)
shots.append(dict(name="quarry_far", t=float(f["t"]), frame=470, move_to_far=True, boulders=True, cam_c=fc, cam_e=fe,
                  fov=42.0, w=1080, h=608, samples=64))
# title / menu background: the finished complex nuraghe with its FOR SHOW curtain and outer walls (as the film's end)
cc = [2.0, -2.0, 9.0]
ce = orbit(cc, a.title_az, a.title_dist, a.title_h, base=0.0)
shots.append(dict(name="title", t=2108.0, frame=1260, walls=True, cam_c=cc, cam_e=ce, fov=a.title_fov, w=608, h=1080, samples=96))
json.dump(shots, open(a.out, "w"), indent=1)
print(len(shots), "shots ->", a.out)

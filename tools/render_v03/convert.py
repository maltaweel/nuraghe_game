"""Converts the v0.3 demo renders (render_v03/final: CPU stills; render_v03/relay_M: GPU vignettes) to WebP in art/
and writes render_v03/manifest.json (one entry per image: scene, camera, frame/stage, samples, device, time, size).
  python3 -B tools/render_v03/convert.py   (from the project folder; needs Pillow)"""
import json, os
from PIL import Image

GP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FINAL = os.path.join(GP, "render_v03", "final")
RELAY = os.path.join(GP, "render_v03", "relay_M", "M")
ART = os.path.join(GP, "art")
os.makedirs(ART, exist_ok=True)
Q = 86

# methods vignettes = the film's methods segment (M) frames, re-rendered at 1080x608 on the GPU relay
VIG = {"h_sledge": (70, "haul_sledge"), "h_rollers": (220, "haul_rollers"), "h_oxen": (360, "haul_oxen"),
       "l_lever": (500, "lift_lever"), "l_stair": (650, "lift_stair"), "l_ramp": (790, "lift_ramp"),
       "l_pulley": (930, "lift_frame")}
relay_times = {}
for line in open(os.path.join(GP, "render_v03", "relay_M", "blender_M.log")):
    if line.startswith("[") and "frame M" in line:
        p = line.split()
        relay_times[int(p[p.index("M") + 1])] = float(line.rsplit("render", 1)[1].strip().rstrip("s"))

man = []
for line in open(os.path.join(FINAL, "manifest.jsonl")):
    e = json.loads(line)
    src = os.path.join(FINAL, e["file"])
    name = {"quarry_near": "vig_q_near", "quarry_far": "vig_q_far"}.get(e["name"], e["name"])
    dst = os.path.join(ART, name + ".webp")
    Image.open(src).convert("RGB").save(dst, "WEBP", quality=Q, method=6)
    e.update(webp="art/" + name + ".webp", webp_bytes=os.path.getsize(dst), webp_quality=Q)
    man.append(e)
for key, (fr, ph) in VIG.items():
    src = os.path.join(RELAY, f"f{fr:04d}.png")
    dst = os.path.join(ART, f"vig_{key}.webp")
    Image.open(src).convert("RGB").save(dst, "WEBP", quality=Q, method=6)
    man.append(dict(name="vig_" + key, file=os.path.relpath(src, GP), scene="viz3d_prototype/blender/anim_v3.py via render_v3.py",
                    data="viz3d_prototype/blender/data/v3 (segment M, the film's methods vignettes)", film_frame=fr,
                    phase=ph, camera="the film's own camera for that frame", w=1080, h=608, samples=128,
                    device="GPU render relay (RTX 3080 Ti, Cycles OptiX, OIDN accurate)", render_s=relay_times.get(fr),
                    webp="art/vig_" + key + ".webp", webp_bytes=os.path.getsize(dst), webp_quality=Q))
json.dump(man, open(os.path.join(GP, "render_v03", "manifest.json"), "w"), indent=1)
tot = sum(e["webp_bytes"] for e in man)
print(len(man), "images,", round(tot / 1e6, 2), "MB WebP; render time",
      round(sum(e["render_s"] or 0 for e in man)), "s")

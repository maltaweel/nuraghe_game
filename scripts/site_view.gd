extends Control
## The building site, v0.3: pre-rendered Blender stills of the project's 3D film scene (art/*.webp, see ASSETS.md).
## The tower image is chosen by the share of blocks set (sim.progress()) and crossfades when the stage changes.
## Insets: the chosen quarry (bottom left, with the haul distance as a dimension line) and the chosen haul method
## (top right). Only pictures change in v0.3; the numbers all come from sim.

var sim: Sim
var t := 0.0
const INK := Color(0.3, 0.26, 0.2)
const FRAME := Color(0.98, 0.95, 0.88)
const FADE_SEC := 1.2

# Level 1: the keep at 9 stages. Level 2: the central tower uses the level-1 images over the first third (as the
# game builds it first), then the two laterals rise together.
const L1_STAGES := [[0.0, "tower_l1_0000"], [0.125, "tower_l1_0125"], [0.25, "tower_l1_0250"],
	[0.375, "tower_l1_0375"], [0.5, "tower_l1_0500"], [0.625, "tower_l1_0625"], [0.75, "tower_l1_0750"],
	[0.875, "tower_l1_0875"], [1.0, "tower_l1_1000"]]
const L2_LATERAL := [[0.2, "tower_l2_lat020"], [0.4, "tower_l2_lat040"], [0.6, "tower_l2_lat060"],
	[0.8, "tower_l2_lat080"], [1.0, "tower_l2_lat100"]]

var _stages := []            # [[progress, image name], ...] for this level
var _stage := -1             # stage shown (target of the crossfade)
var _prev := -1              # stage fading out
var _fade := 1.0             # 0 -> 1 over FADE_SEC
var _tex := {}               # name -> Texture2D, loaded on demand


static func stages_for(towers: int) -> Array:
	if towers == 1:
		return L1_STAGES.duplicate()
	var a := []
	for s in L1_STAGES:
		a.append([s[0] / 3.0, s[1]])
	for s in L2_LATERAL:
		a.append([1.0 / 3.0 + s[0] / 1.5, s[1]])
	return a


func _tex_of(name: String) -> Texture2D:
	if not _tex.has(name):
		_tex[name] = load("res://art/%s.webp" % name)
	return _tex[name]


func _stage_index(p: float) -> int:
	# the last stage whose share has been reached (a stage is never shown before the game gets there)
	var k := 0
	for i in _stages.size():
		if p + 1e-6 >= _stages[i][0]:
			k = i
	return k


func _process(delta: float) -> void:
	t += delta
	if sim != null:
		if _stages.is_empty():
			_stages = stages_for(int(sim.L.towers))
		var k := _stage_index(sim.progress())
		if _stage == -1:
			_stage = k; _fade = 1.0
		elif k != _stage:
			_prev = _stage; _stage = k; _fade = 0.0
		if _fade < 1.0:
			_fade = minf(1.0, _fade + delta / FADE_SEC)
			if _fade >= 1.0:
				if _prev >= 0 and _stages[_prev][1] != _stages[_stage][1]:
					_tex.erase(_stages[_prev][1])      # free the faded-out image (progress only grows)
				_prev = -1
	queue_redraw()


func _cover(tex: Texture2D, dst: Rect2, focus := Vector2(0.5, 0.5), zoom := 1.0, alpha := 1.0) -> void:
	# draws tex scaled to cover dst (cropping the overflow around `focus`, in texture UV)
	var ts := tex.get_size()
	var s := maxf(dst.size.x / ts.x, dst.size.y / ts.y) * zoom
	var src_size := dst.size / s
	var src_pos := (ts - src_size) * focus
	src_pos = src_pos.clamp(Vector2.ZERO, ts - src_size)
	draw_texture_rect_region(tex, dst, Rect2(src_pos, src_size), Color(1, 1, 1, alpha))


func _draw() -> void:
	var W := size.x
	var H := size.y
	draw_rect(Rect2(0, 0, W, H), Color(0.63, 0.64, 0.42))
	if sim == null:
		return
	if _stages.is_empty():
		_stages = stages_for(int(sim.L.towers))
	if _stage == -1:
		_stage = _stage_index(sim.progress())
	var full := Rect2(0, 0, W, H)
	var focus := Vector2(0.42, 0.62)          # keep the towers and the stone yard in view on any aspect
	if _prev >= 0 and _fade < 1.0:
		_cover(_tex_of(_stages[_prev][1]), full, focus)
		_cover(_tex_of(_stages[_stage][1]), full, focus, 1.0, _fade)
	else:
		_cover(_tex_of(_stages[_stage][1]), full, focus)
	var working := sim.hands_today > 0 and sim.result == ""
	# quarry inset (bottom left) and haul inset (top right)
	var iw := clampf(W * 0.36, 150.0, 340.0)
	var ih := iw * 9.0 / 16.0
	var m := 12.0
	var font := get_theme_default_font()
	var q_rect := Rect2(m, H - ih - m - 30.0, iw, ih)
	_inset("vig_q_" + sim.quarry, q_rect, tr("OPT_q_" + sim.quarry), Vector2(0.5, 0.5), 1.0, font)
	var drift := 0.5 + 0.5 * sin(t * 0.35) if working else 0.5   # slow pan while blocks are being hauled
	var h_rect := Rect2(W - iw - m, m, iw, ih)
	_inset("vig_h_" + sim.haul, h_rect, tr("OPT_h_" + sim.haul), Vector2(drift, 0.5), 1.15, font)
	_haul_label(q_rect, W, H, "200 m" if sim.quarry != "far" else "1 km", font)


func _inset(name: String, r: Rect2, caption: String, focus: Vector2, zoom: float, font: Font) -> void:
	draw_rect(r.grow(4.0), FRAME)
	_cover(_tex_of(name), r, focus, zoom)
	draw_rect(r.grow(4.0), INK, false, 2.0)
	# caption on a pale strip under the picture (the option's own short name; trimmed to the inset width)
	var fs := 17
	var txt := caption.split(":")[0].strip_edges()
	while txt.length() > 3 and font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > r.size.x - 12:
		txt = txt.substr(0, txt.length() - 2) + "…"
	var cap := Rect2(r.position.x - 4, r.end.y + 4, r.size.x + 8, fs + 10)
	draw_rect(cap, Color(FRAME, 0.92))
	draw_string(font, Vector2(r.position.x + 4, cap.end.y - 7), txt, HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 8, fs, INK)


func _haul_label(q_rect: Rect2, W: float, H: float, text: String, font: Font) -> void:
	# v0.2 rule kept: the distance is a dimension line with its label on a pale tag, drawn last, over nothing that
	# carries information. It runs from the quarry picture towards the yard at the foot of the tower.
	var fs := 24
	var tw := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var x0 := q_rect.end.x + 10.0
	var x1 := W * 0.80
	var line_y := q_rect.get_center().y
	var cx := (x0 + x1) / 2.0
	var y := line_y + 9.0
	var ink := INK
	var halo := Color(FRAME, 0.85)
	for c in [[halo, 6.0], [ink, 2.0]]:
		draw_line(Vector2(x0, line_y), Vector2(cx - tw / 2 - 12, line_y), c[0], c[1])
		draw_line(Vector2(cx + tw / 2 + 12, line_y), Vector2(x1, line_y), c[0], c[1])
		draw_line(Vector2(x0, line_y - 8), Vector2(x0, line_y + 8), c[0], c[1])
		draw_line(Vector2(x1, line_y - 8), Vector2(x1, line_y + 8), c[0], c[1])
	var box := Rect2(cx - tw / 2 - 8, y - fs, tw + 16, fs + 8)
	draw_rect(box, Color(0.98, 0.95, 0.88, 0.95))
	draw_rect(box, ink, false, 1.5)
	draw_string(font, Vector2(cx - tw / 2, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, ink)

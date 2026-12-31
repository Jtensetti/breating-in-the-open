extends Node3D
## De södra platserna: Old Kettle, Leth, ingången till The Bellfoundry och Mount Orrek utifrån.
##
## Rust äger hus, torn, portar, pelare och kollision. Här kläs samma föremål på plats.
## Tunga former håller sig innanför det som redan bär eller hänger ovanför huvudhöjd.
## Det som ligger på gångbar mark är lågt. Skriptet skapar ingen kollision och inga lampor.
##
## Allt upprepat ritas med MultiMesh: en per form, plats och lager. Bygget sker en gång.

const STEN := 0
const TRA := 1
const BRONS := 2
const GLOD := 3
const TEGEL := 4
const BASALT := 5
const BLAD := 6
const VIMPEL := 7
const VATTEN := 8

const FJARR := 0   # silhuetter, syns på alla avstånd
const NARA := 1    # detaljer med skugga
const GOLV := 2    # detaljer utan skugga

const KETTLE := Vector2(0.0, 570.0)
const LETH := Vector2(400.0, 400.0)
const FOUNDRY := Vector2(-300.0, 760.0)
const ORREK := Vector2(0.0, 950.0)

const YTA := """
shader_type spatial;
render_mode cull_back;
#include "res://skuggor/ljus.gdshaderinc"
global uniform float andning;
global uniform float rorelse;
varying vec3 vp;
varying vec3 wn;
varying vec3 lp;
varying vec3 ton;
varying vec4 egen;   // material, stenar per varv, glöd eller sot, frö
varying float varv;
float h3(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float b3(vec3 p) {
	vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	egen = INSTANCE_CUSTOM; ton = COLOR.rgb; varv = UV.x;
	mat3 m = mat3(MODEL_MATRIX);
	vec3 s2 = max(vec3(dot(m[0], m[0]), dot(m[1], m[1]), dot(m[2], m[2])), vec3(0.000001));
	// Olika skala per axel: räkna normalen här i stället för att lita på instansmatrisen
	wn = normalize(m * (NORMAL / s2));
	lp = VERTEX * sqrt(s2);
	vp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (abs(egen.x - 7.0) < 0.5) {
		float w = clamp(VERTEX.y + 0.5, 0.0, 1.0);
		vec2 ut = normalize(vp.xz + vec2(0.001));
		vec3 sving = vec3(ut.x, 0.0, ut.y) * (andning * 0.32 + 0.11 * sin(TIME * 2.1 + vp.x * 0.7 + vp.z * 0.5));
		vp += sving * w * rorelse;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(vp, 1.0)).xyz;
	}
}
void fragment() {
	int typ = int(egen.x + 0.5);
	vec3 n = normalize(wn);
	float d = length(vp - CAMERA_POSITION_WORLD);
	float nara = 1.0 - smoothstep(18.0, 80.0, d);
	float stor = b3(vp * 0.45 + egen.w * 5.0);
	float korn = 0.5;
	if (nara > 0.0) { korn = mix(0.5, b3(vp * 3.1 + egen.w * 9.0) * 0.6 + b3(vp * 11.0) * 0.4, nara); }
	float puls = 0.86 + 0.14 * sin(TIME * 1.7 + egen.w * 40.0) * rorelse;
	vec3 f = ton; vec3 glod = vec3(0.0);
	float ra = 0.92, bula = korn * 0.03, metall = 0.0, spegling = 0.0;
	// Derivator tas utanför grenarna. Inne i dem är värdet odefinierat på en del grafikkort.
	vec3 px = dFdx(vp), py = dFdy(vp);
	float radbredd = fwidth(vp.y) / 0.46;
	if (typ == 0) {
		f *= 0.8 + stor * 0.27 + (korn - 0.5) * 0.34;
		if (egen.y > 0.5 && abs(n.y) < 0.75) {
			float rad = floor(vp.y / 0.46);
			vec2 c = vec2(varv * egen.y + 0.5 * mod(rad, 2.0), vp.y / 0.46);
			vec2 g = fract(c), cell = floor(c);
			float kant = min(min(g.x, 1.0 - g.x) * 1.9, min(g.y, 1.0 - g.y));
			float murad = mix(smoothstep(0.03, 0.11, kant), 0.88, clamp(radbredd * 2.0, 0.0, 1.0));
			f *= mix(0.48, 1.0, murad) * (0.86 + 0.28 * h3(vec3(mod(cell.x, egen.y), cell.y, 3.0 + floor(egen.w * 31.0))));
			bula += murad * 0.05;
		}
		f = mix(f, vec3(0.43, 0.5, 0.3), smoothstep(0.5, 0.8, stor) * max(n.y, 0.0) * 0.4);
		f *= mix(1.0, 0.38 + 0.4 * stor, egen.z);
	} else if (typ == 1) {
		float ador = b3(vec3((lp.x + lp.z) * 15.0 + egen.w * 9.0, lp.y * 0.9, egen.w * 5.0));
		f *= 0.72 + stor * 0.2 + ador * 0.32; bula = ador * 0.014; ra = 0.82;
	} else if (typ == 2) {
		float patina = smoothstep(0.5, 0.74, stor * 0.62 + korn * 0.38 + n.y * 0.1);
		f = mix(f * (0.78 + korn * 0.44), vec3(0.27, 0.54, 0.47), patina * 0.62);
		ra = mix(0.27, 0.72, patina) + (korn - 0.5) * 0.12; bula = korn * 0.012;
		// Himlen speglas i blank brons. Ärgen är matt och leder inget ljus.
		metall = 0.62 * (1.0 - 0.8 * patina); spegling = 0.5;
	} else if (typ == 3) {
		glod = lin(f) * egen.z * puls * (0.72 + 0.56 * korn); f *= 0.55;
	} else if (typ == 4) {
		f *= 0.74 + 0.36 * fract(egen.w * 7.31) + (korn - 0.5) * 0.3;
		f = mix(f, f * vec3(0.55, 0.52, 0.56), smoothstep(0.55, 0.8, stor) * 0.7); ra = 0.58;
	} else if (typ == 5) {
		f *= 0.72 + stor * 0.42 + (korn - 0.5) * 0.36;
		float spricka = abs(b3(vp * vec3(0.55, 0.3, 0.55) + egen.w * 3.0) - 0.5);
		float linje = 1.0 - smoothstep(0.008, 0.045, spricka);
		glod = lin(vec3(1.0, 0.42, 0.1)) * linje * egen.z * puls; ra = 0.7; bula = korn * 0.05 - linje * 0.04;
	} else if (typ == 6) {
		f *= 0.76 + 0.44 * korn + 0.12 * n.y; glod = lin(f) * 0.09; ra = 1.0;
	} else if (typ == 7) {
		f *= 0.88 + 0.2 * korn; glod = lin(f) * 0.06; ra = 0.95;
	} else {
		float v = abs(n.y) > 0.6 ? b3(vec3(vp.xz * 2.4, TIME * 1.3)) : b3(vec3(vp.x * 3.0, vp.y * 0.9 + TIME * 4.5, vp.z * 3.0));
		f = mix(vec3(0.07, 0.36, 0.42), vec3(0.42, 0.85, 0.84), v);
		f = mix(f, vec3(0.93, 1.0, 0.98), smoothstep(0.68, 0.84, v) * 0.8);
		glod = lin(f) * 0.07; ra = 0.16; bula = v * 0.03; spegling = 0.5;
	}
	float bx = dFdx(bula), by = dFdy(bula);
	if (nara > 0.02) {
		vec3 r1 = cross(py, n), r2 = cross(n, px);
		float det = dot(px, r1);
		vec3 g = sign(det) * (bx * r1 + by * r2);
		vec3 q = abs(det) * n - g * nara;
		if (dot(q, q) > 0.0000000001) { n = normalize(mix(n, normalize(q), 0.7)); }
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = lin(f); ROUGHNESS = clamp(ra, 0.12, 1.0); METALLIC = metall; SPECULAR = spegling;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = glod + ALBEDO * rim * 0.12;
}
void light() {
	float metall = abs(egen.x - 2.0) < 0.5 ? 1.0 : 0.0;
	DIFFUSE_LIGHT += mjukt(dot(NORMAL, LIGHT)) * ATTENUATION * LIGHT_COLOR / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float a2 = pow(ROUGHNESS, 4.0);
	float nh = max(dot(NORMAL, h), 0.0);
	float nam = nh * nh * (a2 - 1.0) + 1.0;
	float spridning = min(a2 / max(PI * nam * nam, 0.0001), 9.0);
	vec3 fr = mix(vec3(0.04), ALBEDO, metall);
	fr += (1.0 - fr) * pow(1.0 - max(dot(VIEW, h), 0.0), 5.0);
	SPECULAR_LIGHT += fr * spridning * 0.3 * max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION * LIGHT_COLOR;
}
"""

const TYG := """
shader_type spatial;
render_mode cull_disabled;
#include "res://skuggor/ljus.gdshaderinc"
global uniform float andning;
global uniform float rorelse;
uniform float rander = 5.0;
uniform float brand = 0.0;
varying vec3 vp;
float h2(vec2 p) { vec3 v = fract(p.xyx * 0.1031); v += dot(v, v.yzx + 33.33); return fract((v.x + v.y) * v.z); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() {
	vp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float vag = sin(TIME * 1.25 + vp.x * 0.32 + vp.z * 0.27) * 0.7 + sin(TIME * 2.6 + vp.x * 0.8 - vp.z * 0.6) * 0.3;
	VERTEX += NORMAL * vag * COLOR.a * (0.12 + 0.3 * abs(andning)) * rorelse;
}
void fragment() {
	float n = brus(UV * vec2(9.0, 14.0)) * 0.6 + brus(UV * 41.0) * 0.4;
	vec3 f = COLOR.rgb;
	float r = abs(fract(UV.x * rander) - 0.5);
	float w = fwidth(UV.x * rander);
	f = mix(f, vec3(0.94, 0.86, 0.7), (1.0 - smoothstep(0.14 - w, 0.14 + w, r)) * 0.75);
	f *= 0.86 + 0.2 * n;
	f *= mix(0.72, 1.0, smoothstep(0.0, 0.025, min(UV.x, 1.0 - UV.x)));
	vec3 glod = vec3(0.0);
	if (brand > 0.0) {
		float kvar = brand - UV.y - (n - 0.5) * 0.5 - (UV.x - 0.5) * 0.45;
		if (kvar < 0.0) { discard; }
		f *= smoothstep(-0.02, 0.24, kvar);
		glod = lin(vec3(1.0, 0.38, 0.1)) * (1.0 - smoothstep(0.0, 0.03, kvar)) * 0.7;
	}
	ALBEDO = lin(f); ROUGHNESS = 0.95; SPECULAR = 0.0; EMISSION = ALBEDO * 0.05 + glod;
}
void light() {
	float d = dot(NORMAL, LIGHT);
	DIFFUSE_LIGHT += (mjukt(d) + max(-d, 0.0) * 0.6) * ATTENUATION * LIGHT_COLOR / PI;
}
"""

# Livslängderna i RÖK delar 3600 sekunder jämnt. Då syns inget hopp när TIME börjar om.
const ROK := """
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
#include "res://skuggor/ljus.gdshaderinc"
global uniform float andning;
varying vec2 uv; varying vec4 fa; varying float ald; varying float fro; varying float under;
float h2(vec2 p) { vec3 v = fract(p.xyx * 0.1031); v += dot(v, v.yzx + 33.33); return fract((v.x + v.y) * v.z); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() {
	vec3 m = MODEL_MATRIX[3].xyz; float r = length(MODEL_MATRIX[1].xyz);
	float hog = INSTANCE_CUSTOM.y;
	ald = fract(TIME / INSTANCE_CUSTOM.z + INSTANCE_CUSTOM.x);
	fro = INSTANCE_CUSTOM.x * 57.3; under = INSTANCE_CUSTOM.w; fa = COLOR; uv = VERTEX.xy;
	// Samma vind som reglerna: ut från Gapet på utandning, in mot det på inandning
	vec2 ut = normalize(m.xz + vec2(0.001));
	m.xz += ut * andning * hog * 0.5 * pow(ald, 1.5) + vec2(0.2, -0.12) * hog * ald * ald;
	m.xz += vec2(sin(fro + ald * 5.0), cos(fro * 1.7 + ald * 4.0)) * r * 0.25 * ald;
	m.y += hog * pow(ald, 0.8);
	float a = fro + ald * 1.2;
	vec2 k = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * VERTEX.xy;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	VERTEX = (VIEW_MATRIX * vec4(m, 1.0)).xyz + vec3(k * r * mix(0.2, 1.0, sqrt(ald)), 0.0);
}
void fragment() {
	float l = length(uv);
	float n = brus(uv * 1.9 + fro) * 0.62 + brus(uv * 4.6 - fro + ald * 2.0) * 0.38;
	float tat = smoothstep(0.05, 0.85, 1.0 - l + (n - 0.5) * 1.1) * (1.0 - smoothstep(0.72, 1.0, l));
	float tid = smoothstep(0.0, 0.1, ald) * (1.0 - smoothstep(0.5, 1.0, ald));
	ALBEDO = lin(fa.rgb * (0.86 + 0.22 * n)); ROUGHNESS = 1.0; SPECULAR = 0.0;
	EMISSION = lin(vec3(1.0, 0.45, 0.16)) * under * pow(1.0 - ald, 7.0);
	ALPHA = clamp(tat * tid * fa.a * smoothstep(1.5, 7.0, -VERTEX.z), 0.0, 1.0);
}
void light() { DIFFUSE_LIGHT += (0.62 + 0.38 * clamp(dot(NORMAL, LIGHT), 0.0, 1.0)) * ATTENUATION * LIGHT_COLOR / PI; }
"""

var _v: Varldsvy
var _yta_mat: ShaderMaterial
var _tyg_mat: ShaderMaterial
var _brand_mat: ShaderMaterial
var _rok_mat: ShaderMaterial
var _former := {}
var _hog := {}               # "form:lager" -> [transformer, färger, egna tal]
var _puffar: Array[Array] = []
var _plats: Node3D
var _ram := Transform3D.IDENTITY
var _lager := FJARR
var _s := RandomNumberGenerator.new()
# Hörn för den yta som byggs just nu
var _pv := PackedVector3Array()
var _pn := PackedVector3Array()
var _pu := PackedVector2Array()
var _pc := PackedColorArray()

# Nella hangs her pan here until a usable clapper reaches the village.
# The shared clock drives the alarm. Passing the hearing boundary cannot ring it.
const CALL_PERIOD := 43.0
const STRIKER_LENGTH := 1.03
const STRIKER_RADIUS := 0.157
const CONTACT_ANGLE := 0.53980
const PAN_HINGE := Vector3(1.36, 4.28, 4.05)
const PAN_CONTACT := Vector3(1.36, 3.60185, 3.77868)
const MALLET_RADIUS := 0.075
var _alarm_mallet: Node3D
var _pan_source := Vector3.ZERO
var _alarm_pan: Node3D
var _alarm_pattern: Node3D
var _alarm_striker: Node3D
var _alarm_axis: Basis
var _last_call := -1
var _delivery := -1
var _resonans := Vector3.ZERO

static func _strike_angle(phase: float, length: float, limit: float) -> float:
	# A short pull to the lip, then a damped pendulum with a fixed suspension.
	var pull := smoothstep(CALL_PERIOD - 0.68, CALL_PERIOD, phase)
	var decay := exp(-phase * 1.32) * (1.0 - smoothstep(3.0, 4.0, phase))
	return limit * (pull + decay * cos(sqrt(9.81 / length) * phase))

func _alarm_tick(p: Vector3, clock: float, clapper: Variant, still: bool) -> bool:
	var state := 0 if clapper == null else (2 if clapper else 1)
	if state != _delivery:
		_alarm_pan.visible = state != 2
		_alarm_pattern.visible = state == 1
		_alarm_mallet.visible = state == 1
		_alarm_striker.visible = state == 2
		_delivery = state
		_last_call = floori(clock / CALL_PERIOD)
	if state == 0: return false
	var call_index := floori(clock / CALL_PERIOD)
	var struck := call_index > _last_call
	_last_call = maxi(_last_call, call_index)
	var source := _resonans if state == 2 else _pan_source
	if source.distance_squared_to(p) > 144.0 * 144.0: return false
	var phase := fposmod(clock, CALL_PERIOD)
	if state == 2:
		var angle := 0.0 if still else _strike_angle(phase, STRIKER_LENGTH, CONTACT_ANGLE)
		_alarm_striker.basis = _alarm_axis * Basis(Vector3.BACK, angle)
	else:
		var arm := PAN_HINGE - PAN_CONTACT
		var angle := 0.0 if still else _strike_angle(phase, arm.length(), atan2(arm.z, arm.y))
		_alarm_mallet.basis = _alarm_axis * Basis(Vector3.RIGHT, angle)
	return struck and source.distance_squared_to(p) <= 78.0 * 78.0

func steg(p: Vector3, tid: float, klapp: Variant) -> void:
	_quay_tick(p, tid, Val.v.mindre_rorelse)
	if _alarm_tick(p, tid, klapp, Val.v.mindre_rorelse):
		Ljud.spela("gjuten" if klapp else "sprucken", _resonans if klapp else _pan_source, 0.78)

func bygg(v: Varldsvy) -> void:
	if _v != null:
		return
	_v = v
	_s.seed = 570950
	_yta_mat = _material(YTA)
	_tyg_mat = _material(TYG)
	_brand_mat = _material(TYG)
	_brand_mat.set_shader_parameter("rander", 1.0)
	_brand_mat.set_shader_parameter("brand", 0.78)
	_rok_mat = _material(ROK)
	_gor_former()
	_old_kettle()
	_leth()
	_bellfoundry()
	_orrek()
	_orreks_klyfta()
	_square_alarm()

# ---- Old Kettle: sotiga ugnshus, en kluven gryta och vattnet från berget ----
func _old_kettle() -> void:
	_borja("OldKettle")
	var m := _mark(KETTLE)
	var sten := Color("8d7b72")
	for n in 9:
		var a := n / 9.0 * TAU + 0.35
		var p := _mark(KETTLE + Vector2(cos(a), sin(a)) * 27.0)
		_ram = Transform3D(Basis(Vector3.UP, a), p)
		if n == 4:
			continue   # stallet får behålla sina öppna sidor
		if n == 0:
			_lager = NARA
			_taktegel(3.12, 2.82, 0.75, 4.05, 6, Color("b8432c"))
			_skorsten(Vector3(0, 4.4, -0.9), 0.5, 5.2, Color("6f6260"), 9.0)
			_puff(_ram * Vector3(0, 9.9, -0.9), Color(0.36, 0.33, 0.35, 0.5), 9, 17.0, 3.6, 15.0, 0.5)
			continue
		var hog := 5.2 + float((n * 3) % 5) * 0.85
		var smoke := Color(0.55, 0.5, 0.5, 0.42) if n % 2 == 0 else Color(0.8, 0.77, 0.74, 0.4)
		if n in OPEN_HOMES:
			_open_home(n, a, p, hog, sten, smoke)
			_pennants(n, a, p, m)
			continue
		_lager = NARA
		_murade_vaggar(sten.lerp(Color("a38b78"), _s.randf()), 0.35, true)
		_taktegel(3.36, 2.36, 1.72, 3.38, 4, Color("bd452d"))
		_taktegel(1.78, 3.34, 0.3, 4.72, 4, Color("a93b2a"))
		_ugn()
		_skorsten(Vector3(1.3, 2.6, 0), 0.82, hog, sten, 12.0)
		_puff(_ram * Vector3(1.3, 3.1 + hog, 0), smoke, 8, 15.0 + n, 3.4, 15.0, 0.35)
		_lager = NARA
		_klatterblom(n)
		_pennants(n, a, p, m)
	_ram = Transform3D(Basis.IDENTITY, m)
	_grytan()
	_akvedukt()
	_ram = Transform3D.IDENTITY
	_lager = GOLV
	# Mjölet dras från bageriet mot luftschaktet. Det syns som ett ljust stråk i stenläggningen.
	var bageri := KETTLE + Vector2(cos(0.35 + 8.0 / 9.0 * TAU), sin(0.35 + 8.0 / 9.0 * TAU)) * 23.0
	var schakt := Vector2(12.0, 562.0)
	var hallfarg := func(p: Vector2, _r: float) -> Color:
		if p.distance_to(schakt) < 3.6 or p.distance_to(Vector2(-12.0, 562.0)) < 3.6: return Color(0, 0, 0, 0)
		var f := Color("a08b78").lerp(Color("776a67"), _s.randf())
		var t := Geometry2D.get_closest_point_to_segment(p, bageri, schakt).distance_to(p)
		if t < 2.0: f = f.lerp(Color("f0e6d2"), (1.0 - t / 2.0) * 0.75)
		return f
	_stenlaggning(KETTLE, 2.6, 22.6, 1.35, hallfarg)
	for d: Array in [["LongTable", 1, 21.6, 0.36], ["FlourSack", 8, 23.6, 0.32], ["FlourSack", 8, 23.9, 0.36], ["FlourSack", 7, 24.4, 0.22], ["BrokenCart", 4, 33.0, 0.12]]:
		var a := float(d[1]) / 9.0 * TAU + 0.35 + float(d[3]) * 0.5
		_rekvisita(d[0], _mark(KETTLE + Vector2(cos(a), sin(a)) * float(d[2])), PI * 0.5 - a, false)
	for n in [2, 5, 8]:
		var a: float = n / 9.0 * TAU + 0.35
		var p := _mark(KETTLE + Vector2(cos(a), sin(a)) * 27.0)
		if n in OPEN_HOMES: a = -a
		_rekvisita("RedLantern", Transform3D(Basis(Vector3.UP, a), p) * Vector3(-2.95, 2.36, 1.0), a, true)
	_ut(210.0)

# Lines from the roofs to the stand of the kettle, high above the yard.
func _pennants(n: int, a: float, p: Vector3, m: Vector3) -> void:
	_ram = Transform3D.IDENTITY
	_lager = NARA
	_vimpellina(p + Vector3.UP * 5.2, m + Vector3(cos(a) * 0.4, 7.7, sin(a) * 0.4), 1.4, 17, [Color("c54227"), Color("efc070"), Color("68283a")], n % 2 == 0)

## Six homes are open. The client library draws their walls and roof around the
## shared floor plan. Local +X points away from the fire, so the door is at -X.
const OPEN_HOMES := [1, 2, 3, 5, 6, 7]   # karna::varld::kettle::HOMES
func _open_home(n: int, a: float, p: Vector3, hog: float, sten: Color, smoke: Color) -> void:
	_ram = Transform3D(Basis(Vector3.UP, -a), p)
	_skorsten(Vector3(1.5, 3.0, 0), 0.55, hog - 0.4, sten, 10.0)
	_puff(_ram * Vector3(1.5, 3.1 + hog, 0), smoke, 8, 15.0 + n, 3.0, 15.0, 0.35)
	_lager = NARA
	_klatterblom(n)

## Hyddans runda vägg får stenskift. Dörr, lykta, fönster och ugnslucka lämnas fria.
func _murade_vaggar(farg: Color, sot: float, ugn: bool) -> void:
	for rad in 4:
		for k in 16:
			var w := (k + 0.5 * (rad % 2)) * TAU / 16.0
			if absf(angle_difference(w, PI)) < 0.54: continue
			if rad >= 2 and (absf(angle_difference(w, 0.67)) < 0.34 or absf(angle_difference(w, 2.47)) < 0.34): continue
			if ugn and rad < 3 and absf(angle_difference(w, 0.0)) < 0.4: continue
			var ljus := farg.lightened(_s.randf() * 0.1).darkened(_s.randf() * 0.12)
			_lagg("lada", _radial(w, 2.47 + _s.randf() * 0.05, 0.28 + rad * 0.5, Vector3(0.22, 0.47, 0.9 + _s.randf() * 0.06)), ljus, STEN, 0.0, sot * _s.randf())

func _taktegel(r0: float, y0: float, r1: float, y1: float, rader: int, farg: Color) -> void:
	var dr := r0 - r1
	var dy := y1 - y0
	var langd := sqrt(dr * dr + dy * dy) / rader
	for i in rader:
		var t := (i + 0.5) / rader
		var r := lerpf(r0, r1, t)
		var antal := maxi(6, int(TAU * r / 0.6))
		for k in antal:
			var w := (k + 0.5 * (i % 2)) * TAU / antal
			var ut := Vector3(cos(w), 0, sin(w))
			var normal := (ut * dy + Vector3.UP * dr).normalized()
			# Nederkanten ligger över raden under, så att pannorna aldrig delar plan
			var upp := ((-ut * dr + Vector3.UP * dy).normalized() - normal * 0.13).normalized()
			var x := Vector3(sin(w), 0, -cos(w))
			var z := x.cross(upp)
			var bredd := TAU * r / antal * 0.95
			_lagg("lada", Transform3D(Basis(x * bredd, upp * langd * 1.28, z * 0.075), ut * r + Vector3.UP * lerpf(y0, y1, t) + normal * 0.07), farg, TEGEL)

func _skorsten(p: Vector3, r: float, h: float, farg: Color, varv: float) -> void:
	var forra := _lager
	_lager = FJARR
	_stang(p, p + Vector3.UP * h * 0.3, r, farg, STEN, "rund", varv, 0.25)
	_stang(p + Vector3.UP * h * 0.3, p + Vector3.UP * h, r * 0.9, farg.darkened(0.1), STEN, "kona", varv, 0.6)
	for d: Array in [[0.3, 1.1, 0.16], [0.93, 0.92, 0.2], [1.0, 1.04, 0.26]]:
		var q := p + Vector3.UP * h * float(d[0])
		_stang(q, q + Vector3.UP * float(d[2]), r * float(d[1]), farg.lightened(0.1), STEN, "rund", varv, 0.5)
	_stang(p + Vector3.UP * h * 0.62, p + Vector3.UP * (h * 0.62 + 0.12), r * 0.88, Color("b87840"), BRONS)
	_stang(p + Vector3.UP * (h + 0.2), p + Vector3.UP * (h + 0.29), r * 0.68, Color("ff7a2a"), GLOD, "rund", 0.0, 0.9)
	_lager = forra

func _ugn() -> void:
	_lagg("lada", _radial(0.0, 2.47, 0.8, Vector3(0.16, 0.9, 0.94)), Color("ff6f22"), GLOD, 0.0, 1.35)
	for k in 9:
		var t := PI * k / 8.0
		var y := Vector3(0, sin(t), cos(t))
		_lagg("lada", Transform3D(Basis(Vector3.RIGHT * 0.32, y * 0.3, Vector3.RIGHT.cross(y) * 0.24), Vector3(2.55, 0.86, 0) + y * 0.63), Color("a89a8c"), STEN)
	_lagg("lada", _radial(0.0, 2.68, 0.3, Vector3(0.44, 0.14, 1.5)), Color("8f8279"), STEN)
	_lagg("lada", _radial(0.0, 2.66, 1.82, Vector3(0.36, 0.07, 1.7)), Color("7d5636"), TRA)
	for k in 5:
		_lagg("klot", Transform3D(Basis.from_scale(Vector3(0.14, 0.11, 0.16)), Vector3(2.68, 1.92, -0.64 + k * 0.32)), Color("cf8b45").darkened(_s.randf() * 0.2), TEGEL)

func _klatterblom(n: int) -> void:
	for k in 26:
		var w := 1.0 + _s.randf() * 1.15 if n % 2 == 0 else -1.7 + _s.randf() * 1.15
		var y := _s.randf() * 2.5
		var r := 2.6 + (0.55 if y > 2.2 else 0.05)
		var stor := 0.1 + _s.randf() * 0.15
		var farg := Color("f6d8d2").lerp(Color("e58c96"), _s.randf()) if k % 3 != 0 else Color("6f8f4c")
		_lagg("klump", Transform3D(Basis(Vector3.UP, _s.randf() * TAU).scaled(Vector3(stor, stor * 0.85, stor)), Vector3(cos(w) * r, y, sin(w) * r)), farg, BLAD)

# The four legs turn inward above the rolled lip. The alarm braces and the
# kettle use the same feet and knees so neither end floats after a resize.
static func _leg_point(ray: Vector3, height: float) -> Vector3:
	var t := (height + 0.2) / 6.0
	return ray * lerpf(4.5, 2.37, t) + Vector3.UP * height

func _grytan() -> void:
	_lager = FJARR
	var koppar := Color("c36f3f")
	# Benen står mellan de fyra vägarna genom gården
	for g in [-57.0, 33.0, 119.0, 210.0]:
		var w := deg_to_rad(g)
		var ray := Vector3(cos(w), 0.0, sin(w))
		var knee := _leg_point(ray, 5.8)
		var crown := ray * 0.28 + Vector3.UP * 7.9
		_stang(_leg_point(ray, -0.2), knee, 0.13, Color("5b4132"), TRA)
		_stang(_leg_point(ray, 0.04), _leg_point(ray, 0.6), 0.19, Color("b9834a"), BRONS)
		_stang(knee.lerp(crown, 0.78), knee.lerp(crown, 0.94), 0.18, Color("b9834a"), BRONS)
		var prior := _s.state
		_stang(knee, crown, 0.13, Color("5b4132"), TRA)
		_lagg("klot", Transform3D(Basis.from_scale(Vector3.ONE * 0.17), knee), Color("b9834a"), BRONS)
		_s.state = prior
	_lagg("ring", Transform3D(Basis.from_scale(Vector3(0.62, 1.4, 0.62)), Vector3(0, 7.55, 0)), Color("d79c55"), BRONS)
	# Sprickan vetter mot vägen från norr. Insidan är räfflad som en klockform.
	var gryta := Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(0, 3.1, 0))
	_lagg("gryta", gryta, koppar, BRONS)
	for k in 18:
		var w := 0.32 + (TAU - 0.64) * k / 17.0
		_stang(gryta * Vector3(cos(w) * 1.52, 0.95, sin(w) * 1.52), gryta * Vector3(cos(w) * 1.68, 1.95, sin(w) * 1.68), 0.055, koppar.darkened(0.2), BRONS)
	for sida in [-1.0, 1.0]:
		var w: float = 0.24 * sida
		for q: Vector2 in [Vector2(1.3, 0.35), Vector2(1.72, 0.95), Vector2(1.86, 1.45), Vector2(1.8, 1.92), Vector2(1.94, 2.26)]:
			_lagg("klot", Transform3D(Basis.from_scale(Vector3(0.1, 0.13, 0.1)), gryta * Vector3(cos(w) * q.x, q.y, sin(w) * q.x)), Color("e2b066"), BRONS)
	_lagg("rund", Transform3D(Basis.from_scale(Vector3(1.45, 0.06, 1.45)), Vector3(0, 3.95, 0)), Color("ff9a45"), GLOD, 0.0, 0.75)
	var forra := Vector3(-1.92, 5.3, 0)
	for k in range(1, 13):
		var t := PI - PI * k / 12.0
		var nasta := Vector3(cos(t) * 1.92, 5.3 + sin(t) * 1.75, 0)
		_stang(forra, nasta, 0.075, Color("e0a25a"), BRONS)
		forra = nasta
	for k in 3:
		_lank(Vector3(0, 7.12 + k * 0.2, 0), Vector3.UP, 0.15, k)
	# Pass a pin through the last vertical link and both sides of the collar.
	var seed_before_pin := _s.state
	_stang(Vector3(0, 7.55, -0.65), Vector3(0, 7.55, 0.65), 0.055, Color("d79c55"), BRONS)
	_s.state = seed_before_pin
	_puff(_ram * Vector3(0, 5.0, 0), Color(0.96, 0.94, 0.9, 0.5), 14, 20.0, 4.2, 12.0, 0.25)

# Cantilever from the two west legs of the kettle. Its front faces the
# casting road. Everything hangs above the paths, within the existing yard.
func _square_alarm() -> void:
	var direction := deg_to_rad(164.5)
	var out := Vector3(cos(direction), 0.0, sin(direction))
	_alarm_axis = Basis(Vector3.UP.cross(out), Vector3.UP, out)
	var base := _mark(KETTLE)
	var frame := Transform3D(_alarm_axis, base)
	var pivot := Vector3(0, 4.0, 3.55)
	_resonans = frame * (pivot - Vector3.UP)
	_lager = NARA
	_borja("CallBeam")
	_plats.transform = frame
	var bronze := Color("bd7e46")
	var edge := Color("ffd288")
	var wood := Color("664032")
	var iron := Color("523d3a")
	var blue := Color("254062")
	var orange := Color("f68837")
	for degrees: float in [119.0, 210.0]:
		var a := deg_to_rad(degrees)
		var ray := _alarm_axis.inverse() * Vector3(cos(a), 0, sin(a))
		var tie := Vector3(signf(ray.x) * 1.54, 4.28, 3.55)
		_bjalk(_leg_point(ray, 4.28), tie, 0.15, 0.16, wood, TRA)
		_bjalk(_leg_point(ray, 2.88), tie, 0.12, 0.13, wood, TRA)
		_stang(tie - Vector3.UP * 0.23, tie + Vector3.UP * 0.22, 0.105, bronze, BRONS)
	_bjalk(Vector3(-1.85, 4.28, 3.55), Vector3(1.85, 4.28, 3.55), 0.26, 0.26, wood, TRA)
	# The maker's painted strip matches the cart, the spill and the split sails.
	_lagg("lada", Transform3D(Basis.from_scale(Vector3(0.96, 0.29, 0.06)), Vector3(0, 4.28, 3.70)), blue, TRA)
	for k in range(-1, 2):
		var diamond := Basis(Vector3.BACK, PI / 4.0) * Basis.from_scale(Vector3(0.145, 0.145, 0.025))
		_lagg("lada", Transform3D(diamond, Vector3(k * 0.25, 4.28, 3.74)), orange, TEGEL)
	var mouth := pivot - Vector3.UP
	_lagg("klocka", Transform3D(Basis.from_scale(Vector3.ONE * 0.82), mouth), bronze, BRONS)
	_lagg("tunnring", Transform3D(Basis.from_scale(Vector3(0.828, 1.8, 0.828)), mouth + Vector3.UP * 0.053), edge, BRONS)
	_stang(pivot, pivot + Vector3.UP * 0.26, 0.092, iron, BRONS)
	_ut(132.0)

	# Empty socket until the delivery. Local origin is the hinge, never the head.
	_borja("WholeClapper")
	_alarm_striker = _plats
	_plats.transform = Transform3D(_alarm_axis, frame * pivot)
	var head := Vector3.DOWN * STRIKER_LENGTH
	_stang(Vector3.ZERO, head, 0.031, iron, BRONS)
	_lagg("klot", Transform3D(Basis.from_scale(Vector3.ONE * STRIKER_RADIUS), head), edge, BRONS)
	_stang(head, head + Vector3.DOWN * 0.29, 0.044, bronze, BRONS)
	_stang(head + Vector3.DOWN * 0.24, head + Vector3.DOWN * 0.30, 0.068, edge, BRONS)
	_ut(132.0)

	_borja("NellasPan")
	_alarm_pan = _plats
	_plats.transform = frame
	var pan := Vector3(1.36, 3.20, 3.53)
	var handle := pan + Vector3.FORWARD * 0.068
	_stang(handle + Vector3.UP * 0.33, handle + Vector3.UP * 1.06, 0.048, iron, BRONS)
	_stang(handle + Vector3.UP * 0.58, handle + Vector3.UP * 0.90, 0.063, orange, TRA)
	_stang(handle + Vector3.UP * 0.35, pan + Vector3(0, 0.35, 0.11), 0.048, iron, BRONS)
	var face := Basis(Vector3.RIGHT, PI / 2.0)
	_lagg("skal", Transform3D(face * Basis.from_scale(Vector3(0.395, 0.25, 0.395)), pan), Color("815041"), BRONS)
	_lagg("ring", Transform3D(face * Basis.from_scale(Vector3(0.423, 0.50, 0.423)), pan + Vector3.BACK * 0.152), edge, BRONS)
	_ut(132.0)

	_borja("PanMallet")
	_alarm_mallet = _plats
	_plats.transform = Transform3D(_alarm_axis, frame * PAN_HINGE)
	var mallet := Vector3.DOWN * PAN_HINGE.distance_to(PAN_CONTACT)
	_stang(Vector3.ZERO, mallet, 0.023, wood, TRA)
	_lagg("klot", Transform3D(Basis.from_scale(Vector3.ONE * MALLET_RADIUS), mallet), edge, BRONS)
	_ut(132.0)
	_pan_source = frame * (PAN_CONTACT - Vector3.BACK * MALLET_RADIUS)

	# The split delivery leaves a clay pattern with a dark shaft impression.
	_borja("ClayPattern")
	_alarm_pattern = _plats
	_plats.transform = frame
	_bjalk(PAN_HINGE - Vector3.BACK * 0.50, PAN_HINGE, 0.096, 0.09, wood, TRA)
	_stang(PAN_HINGE - Vector3.RIGHT * 0.09, PAN_HINGE + Vector3.RIGHT * 0.09, 0.056, bronze, BRONS)
	var tile := Vector3(-1.36, 3.36, 3.55)
	for side: float in [-1.0, 1.0]:
		var hook := tile + Vector3(side * 0.255, 0.46, 0)
		_stang(hook, hook + Vector3.UP * 0.41, 0.021, bronze, BRONS)
	_lagg("lada", Transform3D(Basis.from_scale(Vector3(0.68, 1.02, 0.13)), tile), Color("dc9363"), TEGEL)
	var imprint := tile + Vector3(0, -0.21, 0.068)
	_lagg("klot", Transform3D(Basis.from_scale(Vector3(0.17, 0.17, 0.014)), imprint), iron, TEGEL)
	_stang(imprint, imprint + Vector3.UP * 0.6, 0.04, iron, TEGEL)
	for dy: float in [-0.46, 0.46]:
		var centre := tile + Vector3.UP * dy
		_bjalk(centre - Vector3.RIGHT * 0.35, centre + Vector3.RIGHT * 0.35, 0.16, 0.084, blue, TRA)
	_ut(132.0)
	_alarm_tick(base, 0.0, null, true)

## Vattnet till odlarna bärs av de torn som redan står runt byn.
func _akvedukt() -> void:
	_ram = Transform3D.IDENTITY
	var torn: Array[Vector3] = []
	for i in [11, 12, 13, 0, 1, 2]:
		var a: float = i / 14.0 * TAU + 0.22
		torn.append(_mark(KETTLE + Vector2(cos(a), sin(a)) * 41.0))
	var sten := Color("a59283")
	for i in torn.size():
		var p := torn[i]
		var w := atan2(p.z - KETTLE.y, p.x - KETTLE.x)
		_lager = FJARR
		for d: Array in [[3.72, 0.3, 2.7], [5.0, 2.3, 2.35], [6.2, 0.26, 2.75]]:
			_lagg("lada", Transform3D(Basis(Vector3.UP, -w).scaled(Vector3(float(d[2]), float(d[1]), float(d[2]))), p + Vector3.UP * float(d[0])), sten.darkened(_s.randf() * 0.1), STEN)
		if i == torn.size() - 1: continue
		var q := torn[i + 1]
		var u := (q - p).normalized()
		var sid := Vector3.UP.cross(u)
		_valv(p + u * 1.2 + Vector3.UP * 4.5, q - u * 1.2 + Vector3.UP * 4.5, 1.55, 6.35, 0.5, 1.45, 15, sten)
		_bjalk(p + Vector3.UP * 6.56, q + Vector3.UP * 6.56, 1.75, 0.42, sten.lightened(0.06), STEN)
		for s in [-1.0, 1.0]:
			_bjalk(p + sid * 0.76 * s + Vector3.UP * 6.98, q + sid * 0.76 * s + Vector3.UP * 6.98, 0.24, 0.5, sten.lightened(0.12), STEN)
		_bjalk(p + Vector3.UP * 6.94, q + Vector3.UP * 6.94, 1.26, 0.14, Color.WHITE, VATTEN)
		_lager = NARA
		for k in 30:
			var t := _s.randf()
			var s := -1.0 if _s.randf() < 0.6 else 1.0
			var fall := _s.randf() * _s.randf() * 1.7
			var stor := 0.17 + _s.randf() * 0.22
			var farg := Color("f8dfd6").lerp(Color("e9909c"), _s.randf()) if k % 4 != 0 else Color("71904f")
			_lagg("klump", Transform3D(Basis(Vector3.UP, t * 40.0).scaled(Vector3(stor, stor, stor)), p.lerp(q, t) + sid * s * 0.92 + Vector3.UP * (7.15 - fall)), farg, BLAD)
	# Cistern i ena änden, fritt fall i den andra
	_lager = FJARR
	var c := torn[0]
	_stang(c + Vector3.UP * 6.3, c + Vector3.UP * 8.1, 1.5, sten, STEN, "rund", 16.0)
	_lagg("ring", Transform3D(Basis.from_scale(Vector3(1.6, 2.0, 1.6)), c + Vector3.UP * 7.6), Color("c08348"), BRONS)
	_stang(c + Vector3.UP * 8.1, c + Vector3.UP * 9.8, 1.85, Color("b5432d"), TEGEL, "spets")
	var e := torn[torn.size() - 1]
	var ut := (e - torn[torn.size() - 2]).normalized()
	_bjalk(e + Vector3.UP * 6.8, e + ut * 2.1 + Vector3.UP * 6.7, 1.3, 0.24, Color("b9834a"), BRONS)
	var bas := _mark(Vector2(e.x + ut.x * 2.35, e.z + ut.z * 2.35))
	var tvar := Vector3.UP.cross(ut)
	_lagg("lada", Transform3D(Basis(tvar * 0.95, Vector3.UP * 6.75, tvar.cross(Vector3.UP) * 0.09), bas + Vector3.UP * 3.4), Color.WHITE, VATTEN)
	_lagg("rund", Transform3D(Basis.from_scale(Vector3(1.65, 0.12, 1.65)), bas + Vector3.UP * 0.06), Color.WHITE, VATTEN)
	_lager = NARA
	for k in 13:
		var w := k * TAU / 13.0
		_lagg("klump", Transform3D(Basis(Vector3.UP, w * 3.0) * Basis.from_scale(Vector3(0.42, 0.24, 0.34)), bas + Vector3(cos(w) * 1.75, 0.08, sin(w) * 1.75)), sten, STEN)
	_puff(bas + Vector3.UP * 0.3, Color(0.9, 0.97, 0.98, 0.35), 6, 1.6, 1.7, 5.0, 0.0)

# ---- Leth. Two working cranes and a balance that never hangs level. ----
func _leth() -> void:
	_borja("Leth")
	var m := _mark(LETH)
	var kalk := Color("e9d8b6")
	var hus: Array[Vector3] = []
	for n in 12:
		var a := n / 12.0 * TAU + 0.13
		var p := _mark(LETH + Vector2(cos(a), sin(a)) * 40.0)
		hus.append(p)
		_ram = Transform3D(Basis(Vector3.UP, a).scaled(Vector3.ONE * 1.25), p)
		_lager = NARA
		if n % 4 < 2:
			var farg := Color("b9543a") if n % 4 == 0 else Color("3d7f83")
			_murade_vaggar(kalk, 0.0, false)
			_taktegel(3.36, 2.36, 1.72, 3.38, 4, farg)
			_taktegel(1.78, 3.34, 0.3, 4.72, 4, farg.darkened(0.12))
			_markis(farg.lerp(Color("c98f3a"), 0.4))
		elif n % 4 == 2:
			_taktegel(3.12, 2.82, 0.75, 4.05, 6, Color("a8703a"))
			_puff(_ram * Vector3(0, 5.0, -0.9), Color(0.6, 0.57, 0.57, 0.38), 7, 12.0, 2.8, 15.0, 0.3)
	_ram = Transform3D.IDENTITY
	# Keep the centre of the square and the southern updraft open.
	var nav := m + Vector3.UP * 11.2
	var ringr := 8.0
	_lager = FJARR
	_lagg("tunnring", Transform3D(Basis.from_scale(Vector3(ringr, ringr * 1.3, ringr)), nav), Color("cf9a55"), BRONS)
	for n in [0, 1, 2, 4, 5, 6, 8, 9, 10]:
		var p: Vector3 = hus[n]
		var a: float = n / 12.0 * TAU + 0.13
		var topp := p + Vector3.UP * 14.2
		var kran: bool = n == 1 or n == 8
		_lager = FJARR
		if not kran:
			_stang(p + Vector3.UP * 4.7, topp + Vector3.UP * 0.9, 0.17, Color("6d4c34"), TRA)
			_lagg("klot", Transform3D(Basis.from_scale(Vector3(0.28, 0.36, 0.28)), topp + Vector3.UP * 1.1), Color("e2ac5f"), BRONS)
			_vimpel(topp + Vector3.UP * 0.7, Vector3(-sin(a), 0, cos(a)), 1.0, 2.1, [Color("c54227"), Color("2f7f86"), Color("e0a63f")][n % 3])
		_lager = NARA
		_vimpellina(topp, nav + Vector3(cos(a), 0, sin(a)) * ringr, 1.7, 0, [], true)
	for d: Array in [[0, 1, "c9542f"], [1, 2, "e2b25a"], [4, 5, "2e7d86"], [5, 6, "e6c98d"], [8, 9, "7a3a58"], [9, 10, "cf6a34"]]:
		_segel(hus[d[0]] + Vector3.UP * 14.0, hus[d[1]] + Vector3.UP * 14.0, nav, ringr, float(d[0]) / 12.0 * TAU + 0.13, float(d[1]) / 12.0 * TAU + 0.13, Color(str(d[2])))
	_kran(hus[8], 8.0 / 12.0 * TAU + 0.13 + 0.55, true)
	_kran(hus[1], 1.0 / 12.0 * TAU + 0.13 - 0.55, false)
	_vagen(nav, ringr)
	# The paving traces the trade routes in four colours.
	_ram = Transform3D.IDENTITY
	_lager = GOLV
	var hallfarg := func(p: Vector2, r: float) -> Color:
		var o := p - LETH
		if p.distance_to(LETH + Vector2(0, 24)) < 3.8: return Color(0, 0, 0, 0)
		for k in 3:
			var w := k / 3.0 * TAU + 0.6
			if p.distance_to(LETH + Vector2(cos(w), sin(w)) * 14.0) < 1.7: return Color(0, 0, 0, 0)
		var f := Color("cdbb9b").lerp(Color("ab9a86"), _s.randf())
		var strale := absf(angle_difference(fposmod(o.angle(), TAU / 8.0), TAU / 16.0))
		if r < 21.0 and strale < 0.3 * (1.0 - r / 23.0): f = [Color("b5553b"), Color("3f7f85"), Color("d0a04c"), Color("76506a")][int(fposmod(o.angle(), TAU) / (TAU / 8.0)) % 4]
		elif absf(r - 21.8) < 0.9: f = Color("6f6a70")
		return f
	_stenlaggning(LETH, 2.2, 33.0, 1.6, hallfarg)
	for d: Array in [["AppleStall", 0, 35.0, 0.0], ["SealedCrate", 4, 36.2, 0.09], ["SealedCrate", 4, 36.0, 0.13], ["SealedCrate", 9, 36.2, -0.1], ["FlourSack", 8, 36.0, 0.1], ["LongTable", 5, 34.4, 0.16], ["SurveyPipes", 9, 35.8, 0.12]]:
		var a := float(d[1]) / 12.0 * TAU + 0.13 + float(d[3])
		_rekvisita(d[0], _mark(LETH + Vector2(cos(a), sin(a)) * float(d[2])), PI * 0.5 - a, false)
	_ut(220.0)
	# Moving parts must not reseed the next district's procedural details.
	var state := _s.state
	for rig in _hoists: _rig_load(rig)
	_s.state = state

func _markis(farg: Color) -> void:
	var ram := _ram
	var form := func(u: float, w: float) -> Vector3:
		var v := PI * 0.5 + (w - 0.5) * 1.7
		var r := lerpf(2.45, 4.0, u)
		return ram * Vector3(cos(v) * r, 2.2 - 0.34 * u - 0.12 * sin(u * PI) - 0.05 * absf(sin(w * PI * 6.0)) * u, sin(v) * r)
	_duk(form, 5, 18, farg, _tyg_mat, 0.12, 170.0)
	for w: float in [PI * 0.5 - 0.84, PI * 0.5 + 0.84]:
		_stang(Vector3(cos(w) * 2.5, 1.35, sin(w) * 2.5), Vector3(cos(w) * 3.95, 1.86, sin(w) * 3.95), 0.045, Color("6b4a33"), TRA)

func _segel(a: Vector3, b: Vector3, nav: Vector3, r: float, va: float, vb: float, farg: Color) -> void:
	var ra := nav + Vector3(cos(va), 0, sin(va)) * r
	var rb := nav + Vector3(cos(vb), 0, sin(vb)) * r
	var form := func(u: float, w: float) -> Vector3:
		var bage := 4.0 * w * (1.0 - w)
		var t := lerpf(0.05 + 0.17 * bage, 0.96 - 0.06 * bage, u)
		var hang := 1.7 * 4.0 * t * (1.0 - t)
		return a.lerp(ra, t).lerp(b.lerp(rb, t), w) - Vector3.UP * (hang + 1.15 * bage * (1.0 - 0.5 * t))
	_duk(form, 12, 14, farg, _tyg_mat, 1.0, 0.0)

func _kran(p: Vector3, v: float, skal: bool) -> void:
	_lager = FJARR
	var ut := Vector3(cos(v), 0, sin(v))
	var sid := Vector3.UP.cross(ut)
	var ek := Color("6a4830")
	var topp := p + Vector3.UP * 15.6
	var spets := p + ut * 11.5 + Vector3.UP * 17.2
	_stang(p + Vector3.UP * 4.6, topp, 0.34, ek, TRA)
	for s in [-1.0, 1.0]:
		_bjalk(p + sid * 0.42 * s + Vector3.UP * 8.0, spets + sid * 0.12 * s, 0.26, 0.4, ek.lightened(0.05), TRA)
		_bjalk(p + sid * 0.42 * s + Vector3.UP * 8.0, p - ut * 4.6 + sid * 0.42 * s + Vector3.UP * 9.0, 0.24, 0.34, ek, TRA)
	for k in range(1, 8):
		var q := (p + Vector3.UP * 8.0).lerp(spets, k / 8.0)
		var halv := lerpf(0.42, 0.12, k / 8.0)
		_stang(q - sid * halv, q + sid * halv, 0.07, Color("c08a4a"), BRONS)
	_stang(topp, spets, 0.05, Color("cbb487"), TRA)
	_stang(topp, p - ut * 4.6 + Vector3.UP * 9.0, 0.05, Color("cbb487"), TRA)
	_lagg("lada", Transform3D(Basis(sid * 1.5, Vector3.UP * 1.5, sid.cross(Vector3.UP) * 1.2), p - ut * 4.5 + Vector3.UP * 8.1), Color("8f8a86"), STEN)
	# The drum and head sheave share a tangent. Pay out over the outer edge.
	var wheel := p + sid * 1.55 + Vector3.UP * 7.2
	var drum := wheel - sid * 0.53
	var head := spets + sid * 1.02
	var rope := Color("cbb487")
	var brass := Color("d9a05a")
	_lagg("ring", Transform3D(_axel(sid) * Basis.from_scale(Vector3(1.9, 3.4, 1.9)), wheel), ek.lightened(0.12), TRA)
	for centre: Vector3 in [drum, head]:
		_stang(centre - sid * 1.38, centre + sid * 0.68, 0.14, ek, TRA)
		_stang(centre - sid * 0.18, centre + sid * 0.18, DRUM_RADIUS - 0.04, rope, TRA)
		for edge: float in [-1.0, 1.0]:
			_stang(centre + sid * (edge * 0.17), centre + sid * (edge * 0.23), DRUM_RADIUS + 0.09, brass, BRONS)
		_stang(centre + sid * 0.65, centre + sid * 0.75, 0.19, brass, BRONS)
	var tangent := (head - drum).cross(sid).normalized() * DRUM_RADIUS
	_stang(drum + tangent, head + tangent, 0.04, rope, TRA)
	var rig := Hoist.new()
	rig.water = skal
	rig.frame = Basis(sid, Vector3.UP, ut)
	rig.wheel = wheel
	rig.anchor = head + ut * DRUM_RADIUS
	if not skal:
		# Twin ochre bands identify the weighing crew from across the quay.
		for height: float in [11.5, 12.2]:
			var mark := p + Vector3.UP * height
			_stang(mark, mark + Vector3.UP * 0.34, 0.36, Color("9b382c"), TRA)
			_stang(mark, mark + Vector3.UP * 0.09, 0.37, brass, BRONS)

	_hoists.append(rig)

const DRUM_RADIUS := 0.46
const LIFT_PERIOD := 36.0
const SLING_HEIGHT := 2.35
const REST_DROP := 6.25

class Hoist:
	var water: bool
	var frame: Basis
	var wheel: Vector3
	var anchor: Vector3
	var line: Node3D
	var load_root: Node3D
	var spokes: Node3D
	var _rise := INF

	func wind(rise: float) -> void:
		if rise == _rise: return
		_rise = rise
		var drop := REST_DROP - rise
		line.transform = Transform3D(Basis.from_scale(Vector3(1, drop, 1)), anchor)
		load_root.transform = Transform3D(frame, anchor - Vector3.UP * drop)
		spokes.transform = Transform3D(frame * Basis(Vector3.RIGHT, -rise / DRUM_RADIUS), wheel)

var _hoists: Array[Hoist] = []
var _parked := true

func _rig_load(rig: Hoist) -> void:
	_lager = FJARR
	var label := "Water" if rig.water else "Bales"
	_borja(label + "Line")
	rig.line = _plats
	_stang(Vector3.ZERO, Vector3.DOWN, 0.04, Color("cbb487"), TRA)
	_ut(0.0)

	_borja(label + "Spokes")
	rig.spokes = _plats
	for k in 5:
		var ray := Vector3(0, sin(k * PI / 5.0), cos(k * PI / 5.0)) * 1.8
		_stang(-ray, ray, 0.065, Color("714832"), TRA)
	# A repaired spoke carries one bright sleeve.
	_stang(Vector3.BACK * 1.12, Vector3.BACK * 1.61, 0.09, Color("eaaf52"), BRONS)
	_ut(0.0)

	_borja(label + "Load")
	rig.load_root = _plats
	_stang(Vector3.DOWN * 0.15, Vector3.UP * 0.14, 0.125, Color("c88643"), BRONS)
	if rig.water:
		_vattenskal(Vector3.DOWN * SLING_HEIGHT, 1.25, true)
	else:
		_bale_sling()
	_ut(0.0)
	rig.wind(0.0)

# Two stamps for the same basket. Bram can tell you why.
func _bale_sling() -> void:
	var canvas := [Color("c69f6a"), Color("e5d6b4"), Color("f0c98e")]
	var base := Vector3.DOWN * SLING_HEIGHT
	var hemp := Color("bd9764")
	var oak := Color("71422d")
	var red := Color("aa3a28")
	var centres := [Vector3.LEFT * 0.52, Vector3.RIGHT * 0.52, Vector3.UP * 0.72]
	for n in 3:
		var p: Vector3 = base + centres[n]
		_lagg("lada", Transform3D(Basis.from_scale(Vector3(1, 0.70, 1.3)), p), canvas[n], BLAD)
		for z: float in [-0.38, 0.38]:
			_lagg("lada", Transform3D(Basis.from_scale(Vector3(1.025, 0.72, 0.07)), p + Vector3.BACK * z), oak, TRA)
	for i in range(-2, 3):
		_lagg("lada", Transform3D(Basis.from_scale(Vector3(2.12, 0.1, 0.28)), base + Vector3(0, -0.41, i * 0.29)), oak, TRA)
	for side: float in [-1.0, 1.0]:
		var sill := base + Vector3(0, -0.53, side * 0.53)
		var bar := base + Vector3(0, 1.14, side * 0.53)
		for crossbar: Vector3 in [sill, bar]:
			_lagg("lada", Transform3D(Basis.from_scale(Vector3(2.54, 0.14, 0.14)), crossbar), oak, TRA)
		for x: float in [-1.14, 1.14]:
			var offset := Vector3.RIGHT * x
			_stang(sill + offset, bar + offset, 0.043, hemp, TRA)
			_stang(bar + offset, Vector3.ZERO, 0.043, hemp, TRA)
			_stang(bar + offset * 0.94, bar + offset * 1.04, 0.105, hemp, TRA)
		var patch := base + Vector3(0, 0.72, side * 0.655)
		_lagg("lada", Transform3D(Basis.from_scale(Vector3(0.66, 0.46, 0.024)), patch), red, TRA)
		for x: float in [-0.13, 0.13]:
			var stamp := patch + Vector3.RIGHT * x
			_stang(stamp, stamp + Vector3.BACK * (side * 0.025), 0.094, Color("f4c769"), BRONS)

func _quay_tick(p: Vector3, clock: float, still: bool) -> void:
	var distance_sq := Vector2(p.x, p.z).distance_squared_to(LETH)
	if still or not visible or distance_sq >= 180.0 * 180.0:
		if not _parked:
			for rig in _hoists: rig.wind(0.0)
			_parked = true
		return
	_parked = false
	var strength := 1.0 - smoothstep(135.0, 180.0, sqrt(distance_sq))
	for rig in _hoists:
		var t := fposmod(clock + (15.0 if rig.water else 0.0), LIFT_PERIOD)
		var lift := smoothstep(0, 10, t) - smoothstep(16, 29, t)
		rig.wind((lift - 0.5) * (2.4 if rig.water else 4.0) * strength)

func _vattenskal(p: Vector3, s: float, vatten: bool) -> void:
	_lagg("skal", Transform3D(Basis.from_scale(Vector3.ONE * s), p), Color("c67a45"), BRONS)
	_lagg("rund", Transform3D(Basis.from_scale(Vector3(s * 0.88, 0.05, s * 0.88)), p + Vector3.UP * s * 0.46), Color.WHITE if vatten else Color("e0b85c"), VATTEN if vatten else BLAD)
	for k in 3:
		var w := k * TAU / 3.0
		_stang(p + Vector3(cos(w) * s, s * 0.6, sin(w) * s), p + Vector3.UP * (s * 0.6 + 1.6), 0.03, Color("cbb487"), TRA)

## The public balance carries water in one pan and grain in the other.
func _vagen(nav: Vector3, r: float) -> void:
	_lager = FJARR
	for k in 4:
		var w := k * TAU / 4.0 + 0.4
		_stang(nav + Vector3(cos(w), 0, sin(w)) * r, nav + Vector3.UP * 1.2, 0.05, Color("cbb487"), TRA)
	var mitt := nav - Vector3.UP * 0.6
	_stang(nav + Vector3.UP * 1.2, mitt, 0.07, Color("d9a05a"), BRONS)
	var ar := Vector3(cos(0.6) * 3.0, 0.42, sin(0.6) * 3.0)
	_bjalk(mitt - ar, mitt + ar, 0.2, 0.32, Color("d9a05a"), BRONS)
	_lagg("klot", Transform3D(Basis.from_scale(Vector3.ONE * 0.4), mitt), Color("edbd70"), BRONS)
	_vattenskal(mitt - ar - Vector3.UP * 2.2, 0.95, true)
	_vattenskal(mitt + ar - Vector3.UP * 2.2, 0.95, false)

# ---- The Bellfoundry: sex valv bär klockorna, den största hänger över porten ----
func _bellfoundry() -> void:
	_borja("Bellfoundry")
	var m := _mark(FOUNDRY)
	var rod := Color("b9674a")
	var ljus := Color("d59a72")
	var pelare: Array[Vector3] = []
	_ram = Transform3D.IDENTITY
	for i in 6:
		var w := i / 6.0 * TAU + 0.5
		var ut := Vector3(cos(w), 0, sin(w))
		var p := _mark(FOUNDRY + Vector2(cos(w), sin(w)) * 10.0)
		pelare.append(p)
		_ram = Transform3D(Basis(Vector3.UP, -w), p)
		_lager = FJARR
		# Fyra smala kolonner runt obelisken. Dess tecken syns mellan dem.
		for x in [-1.0, 1.0]:
			for z in [-1.0, 1.0]:
				_stang(Vector3(x * 0.41, 0, z * 0.41), Vector3(x * 0.41, 3.8, z * 0.41), 0.12, ljus, STEN)
		_lagg("lada", Transform3D(Basis.from_scale(Vector3(1.24, 0.2, 1.24)), Vector3(0, 0.08, 0)), ljus, STEN)
		for d: Array in [[3.9, 0.4, 1.3], [4.35, 0.5, 1.65], [4.9, 0.6, 2.0], [7.4, 4.5, 1.85], [9.85, 0.4, 2.25]]:
			_lagg("lada", Transform3D(Basis.from_scale(Vector3(float(d[2]), float(d[1]), float(d[2]))), Vector3(0, float(d[0]), 0)), rod.lerp(ljus, _s.randf() * 0.5), STEN)
		for y in [5.9, 8.9]:
			_lagg("lada", Transform3D(Basis.from_scale(Vector3(1.95, 0.14, 1.95)), Vector3(0, y, 0)), Color("c68a48"), BRONS)
		# Polerad skiva som kastar ljus vidare in mot gården
		_stang(Vector3(-0.9, 7.3, 0), Vector3(-1.06, 7.32, 0), 0.72, Color("f0c274"), BRONS)
		if i == 1 or i == 3:
			_skorsten(Vector3(0, 10.0, 0), 0.85, 5.0, rod.darkened(0.12), 12.0)
			_puff(_ram * Vector3(0, 15.4, 0), Color(0.42, 0.37, 0.37, 0.48), 10, 22.0, 4.6, 20.0, 0.6)
		# Revben upp mot navet
		_ram = Transform3D.IDENTITY
		_lager = FJARR
		var a0 := p + Vector3.UP * 9.9
		var a1 := m + ut * 8.6 + Vector3.UP * 15.6
		var a2 := m + ut * 1.0 + Vector3.UP * 16.2
		var forra := a0
		for k in range(1, 10):
			var t := k / 9.0
			var nasta := a0.lerp(a1, t).lerp(a1.lerp(a2, t), t)
			_bjalk(forra, nasta + (nasta - forra) * 0.06, 0.62 - 0.2 * t, 0.75 - 0.25 * t, rod.lerp(ljus, _s.randf() * 0.4), STEN)
			forra = nasta
	for i in 6:
		var p := pelare[i]
		var q := pelare[(i + 1) % 6]
		var u := (q - p).normalized()
		var mitt := (p + q) * 0.5
		_lager = FJARR
		_valv(p + u * 0.85 + Vector3.UP * 5.3, q - u * 0.85 + Vector3.UP * 5.3, 3.1, 9.65, 0.62, 1.4, 13, rod)
		_bjalk(p + Vector3.UP * 9.82, q + Vector3.UP * 9.82, 1.75, 0.34, ljus, STEN)
		var s := 0.78 + 0.12 * ((i * 5) % 4)
		_klocka(mitt + Vector3.UP * (7.75 - 1.42 * s), s, atan2(u.z, u.x))
		_lager = NARA
		_blaregn(p + u, q - u, 10.0, i)
	_lager = FJARR
	_lagg("ring", Transform3D(Basis.from_scale(Vector3(1.75, 3.2, 1.75)), m + Vector3.UP * 16.1), Color("d9a05a"), BRONS)
	_stang(m + Vector3.UP * 16.0, m + Vector3.UP * 17.0, 1.2, rod, STEN)
	_stang(m + Vector3.UP * 17.0, m + Vector3.UP * 20.4, 0.55, Color("d9a05a"), BRONS, "spets")
	for k in 3:
		_lank(m + Vector3.UP * (14.95 + k * 0.42), Vector3.UP, 0.32, k)
	_klocka(m + Vector3.UP * 11.1, 2.55, 0.4)
	# Glöden inne i den stora klockan syns först när man står under den
	_lagg("rund", Transform3D(Basis.from_scale(Vector3(1.6, 0.1, 1.6)), m + Vector3.UP * 12.6), Color("ff8b35"), GLOD, 0.0, 1.0)
	_puff(m + Vector3.UP * 17.0, Color(0.93, 0.88, 0.8, 0.34), 8, 16.0, 4.0, 15.0, 0.0)
	# Den brända fanan sitter på pelaren som möter vägen
	var w5 := 5.0 / 6.0 * TAU + 0.5
	var ut5 := Vector3(cos(w5), 0, sin(w5))
	var sid5 := Vector3.UP.cross(ut5)
	var fast := pelare[5] + ut5 * 1.2 + Vector3.UP * 9.4
	_stang(fast - sid5 * 1.1, fast + sid5 * 1.1, 0.07, Color("c68a48"), BRONS)
	var fana := func(u: float, w: float) -> Vector3:
		return fast + sid5 * (w - 0.5) * 2.0 - Vector3.UP * u * 5.0 + ut5 * (0.08 + 0.12 * sin(w * PI * 2.0 + u * 2.0) * u)
	_duk(fana, 16, 8, Color("a8283a"), _brand_mat, 0.6, 0.0)
	# Nedsänkta gjutformar, i nivå med marken och svalnade
	_lager = GOLV
	var riktning := Vector2(cos(2.1), sin(2.1))
	for k in 5:
		var q := _mark(FOUNDRY + riktning * 15.0 + riktning.orthogonal() * (k - 2) * 3.3)
		var r := 0.95 + 0.12 * ((k * 2) % 5)
		_lagg("rund", Transform3D(Basis.from_scale(Vector3(r, 0.06, r)), q + Vector3.UP * 0.03), Color("2c2527"), BASALT, 0.0, 0.18)
		_lagg("ring", Transform3D(Basis.from_scale(Vector3(r * 1.12, 0.9, r * 1.12)), q + Vector3.UP * 0.05), Color("b9834a"), BRONS)
		for j in 14:
			_lagg("lada", Transform3D(Basis(Vector3.UP, -j * TAU / 14.0) * Basis.from_scale(Vector3(r * 0.42, 0.05, 0.07)), q + Vector3(cos(j * TAU / 14.0) * r * 0.74, 0.07, sin(j * TAU / 14.0) * r * 0.74)), Color("6c5148"), STEN)
	var hallfarg := func(_p: Vector2, r: float) -> Color:
		return Color("5d4a48") if absf(r - 8.0) < 0.7 else Color("b87a5c").lerp(Color("8f5b4a"), _s.randf())
	_stenlaggning(FOUNDRY, 1.6, 13.4, 1.3, hallfarg)
	_casting_sails(m, pelare)
	_collar_fragments()
	_ut(200.0)

# The mould's jacket broke in transit. Two pieces still show the same
# curved section and rolled brass lip. They lie on the worn approach,
# leaving the cart lane, the fuel boundary and the casting bed intact.
func _collar_fragments() -> void:
	var state := _s.state
	_lager = NARA
	var bed: Vector2 = _v.foundry_spill()[1]
	var lane: Vector2 = _v.foundry_lane()[4]
	var uphill := (bed - lane).normalized()
	var along := uphill.orthogonal()
	for k in 2:
		var centre := lane + uphill * (3.15 + 2.45 * k) + along * (0.32 - 0.79 * k)
		var prev := Vector3.ZERO
		for i in 7:
			var a := (i - 3.0) * (0.39 if k == 0 else 0.26)
			var q := centre + (uphill * cos(a) + along * sin(a)) * (0.78 if k == 0 else -0.78)
			var here := _mark(q) + Vector3.UP * 0.055
			if i > 0:
				_bjalk(prev, here, 0.29, 0.21, Color("7d4730"), STEN)
				var rim := Vector3.UP * 0.123
				_stang(prev + rim, here + rim, 0.069, Color("f2bc59") if i < 5 else Color("4ea795"), BRONS)
			prev = here
	_s.state = state

# Two unequal yards carry the outline of a cracked bell. The open seam
# frames the original spire from the road. From above the yards curve
# away from one another like the two halves of the discarded mould.
const CASTING_AXIS := Vector3(0.6, 0.0, 0.8)
const CASTING_FACE := Vector3(0.8, 0.0, -0.6)
const CASTING_CANVAS := preload("res://skuggor/casting_sail.gdshader")

static func _sail_point(m: Vector3, side: float, u: float, w: float) -> Vector3:
	var short := side < 0.0
	var lip := pow(u, 3.8)
	var throat := 1.18 + u * 0.38 + lip * 0.81
	var width := 1.45 + 5.2 * sqrt(u + 0.014) + lip * 3.65
	var span := throat + w * width * (0.87 if short else 1.0)
	var crown := 29.0 if short else 32.5
	var height := lerpf(crown, 17.1, u) - w * (1.2 - 1.78 * u)
	# Keep the resting section on the chord of its ropes. The pleats
	# alternate across it, so neither yard has a built-in wind direction.
	var fold := 0.09 * sin(PI * w) * sin(PI * 6.0 * w) * sin(PI * u)
	var depth := side * (0.34 + w * (1.3 + 2.4 * u)) + fold
	return m + CASTING_AXIS * side * span + Vector3.UP * height + CASTING_FACE * depth

func _casting_sails(m: Vector3, pillars: Array[Vector3]) -> void:
	var state := _s.state
	_lager = FJARR
	_ram = Transform3D.IDENTITY
	var hub := m + Vector3.UP * 16.3
	var wood := Color("593931")
	var brass := Color("dda85e")
	var rope := Color("654334")
	for side: float in [-1.0, 1.0]:
		var surface := func(u: float, w: float) -> Vector3:
			return _sail_point(m, side, u, w)
		var head := _sail_point(m, side, 0.0, 0.0)
		var foot := _sail_point(m, side, 1.0, 0.0)
		var tip := _sail_point(m, side, 1.0, 1.0)
		var step := pillars[4 if side < 0.0 else 0] + Vector3.UP * 9.9
		var finial := head + Vector3.UP * 1.15
		_stang(hub, foot, 0.24, brass, BRONS)
		_stang(step, tip, 0.21, wood, TRA)
		_stang(step, foot, 0.16, brass, BRONS)
		_stang(step, head, 0.064, rope, TRA)
		_stang(head, finial, 0.16, brass, BRONS, "spets")
		_lagg("klot", Transform3D(Basis.from_scale(Vector3.ONE * 0.24), finial), brass, BRONS)
		# Follow the boltrope with a bent mast and a lighter outer stay.
		for i in 12:
			var u := float(i) / 12.0
			var v := float(i + 1) / 12.0
			for edge: float in [0.0, 1.0]:
				var a := _sail_point(m, side, u, edge)
				var b := _sail_point(m, side, v, edge)
				_stang(a, b, 0.175 if edge == 0.0 else 0.053, wood, TRA)
				if edge == 0.0 and i % 3 == 0:
					_stang(a, a.lerp(b, 0.23), 0.213, brass, BRONS)
		for edge: float in [0.0, 1.0]:
			for i in 6:
				var a := _sail_point(m, side, edge, float(i) / 6.0)
				var b := _sail_point(m, side, edge, float(i + 1) / 6.0)
				_stang(a, b, 0.13, brass if i % 2 == 0 else wood, BRONS if i % 2 == 0 else TRA)
		var mat := ShaderMaterial.new()
		mat.shader = CASTING_CANVAS
		mat.set_shader_parameter("yard_side", side)
		_duk(surface, 24, 18, Color("f6e1b4"), mat, 1.0, 0.0)
		var cloth := _plats.get_child(-1) as MeshInstance3D
		cloth.name = "MendedYard" if side < 0.0 else "MasterYard"
		cloth.extra_cull_margin = 2.0
	_s.state = state

func _klocka(p: Vector3, s: float, v: float) -> void:
	_lagg("klocka", Transform3D(Basis(Vector3.UP, v).scaled(Vector3.ONE * s), p), Color("c98b45"), BRONS)
	_lagg("ring", Transform3D(Basis.from_scale(Vector3(0.86, 0.9, 0.86) * s), p + Vector3.UP * 0.3 * s), Color("efb85b"), BRONS)
	_lagg("ring", Transform3D(Basis.from_scale(Vector3(0.65, 0.8, 0.65) * s), p + Vector3.UP * 0.98 * s), Color("efb85b"), BRONS)
	_stang(p + Vector3.UP * 1.36 * s, p + Vector3.UP * 0.05 * s, 0.045 * s, Color("5e4633"), BRONS)
	_lagg("klot", Transform3D(Basis.from_scale(Vector3(0.14, 0.2, 0.14) * s), p + Vector3.UP * 0.02 * s), Color("8d6138"), BRONS)
	var u := Vector3(cos(v), 0, sin(v)) * 0.75 * s
	_bjalk(p - u + Vector3.UP * 1.5 * s, p + u + Vector3.UP * 1.5 * s, 0.24 * s, 0.24 * s, Color("5d412f"), TRA)

func _blaregn(a: Vector3, b: Vector3, y: float, fro: int) -> void:
	for k in 13:
		var t := (k + _s.randf()) / 13.0
		var utat := (a.lerp(b, t) - _mark(FOUNDRY)) * Vector3(1, 0, 1)
		var p := a.lerp(b, t) + utat.normalized() * (0.95 + _s.randf() * 0.15) + Vector3.UP * y
		var stor := 0.34 + _s.randf() * 0.25
		_lagg("klump", Transform3D(Basis(Vector3.UP, t * 30.0) * Basis.from_scale(Vector3(stor * 1.3, stor * 0.7, stor)), p), Color("6d8a48").lerp(Color("8fa350"), _s.randf()), BLAD)
		if (k + fro) % 3 == 0: continue
		var langd := 4 + _s.randi() % 6
		for j in langd:
			var r := 0.21 * (1.0 - 0.75 * j / langd)
			_lagg("klump", Transform3D(Basis(Vector3.UP, j * 2.4).scaled(Vector3(r, 0.2, r)), p - Vector3.UP * (0.35 + j * 0.29)), Color("8c62c0").lerp(Color("cfa9e4"), float(j) / langd * 0.6 + _s.randf() * 0.3), BLAD)

# ---- Mount Orrek: andpelaren har blivit bergets kluvna krön ----
func _orrek() -> void:
	_borja("MountOrrek")
	var m := _mark(ORREK)
	var svart := Color("3d3638")
	_ram = Transform3D(Basis.IDENTITY, m)
	_lager = FJARR
	# Pelarens verkliga stöd är sex meter i radie. Basalten fyller samma mått.
	for k in 30:
		var w := k * TAU / 30.0
		if k % 5 == 4: continue   # springorna släpper fram de gamla ljusslingorna
		var h := 7.0 + 25.0 * absf(sin(k * 2.17)) * (0.55 + 0.45 * _s.randf())
		var r := 5.2 + 0.1 * (k % 3)
		_lagg("hex", Transform3D(Basis(Vector3.UP, _s.randf()).scaled(Vector3(0.62, h + 1.5, 0.62)), Vector3(cos(w) * r, (h - 1.5) * 0.5, sin(w) * r)), svart.lightened(_s.randf() * 0.13), BASALT, 0.0, 0.55)
	for y in [2.6, 13.0, 25.0]:
		_lagg("ring", Transform3D(Basis.from_scale(Vector3(6.25, 7.0, 6.25)), Vector3(0, y, 0)), Color("a8713d"), BRONS)
	# Två horn med springan mot vägen. Det östra är avbrutet och lagat.
	_horn(PackedVector3Array([Vector3(-5.4, 31, 0), Vector3(-13.5, 43, 1), Vector3(-15, 62, 0), Vector3(-3.5, 78, -1)]), 3.1, 15, svart)
	_horn(PackedVector3Array([Vector3(5.4, 31, 0), Vector3(12.5, 41, -1), Vector3(15.0, 54, 0), Vector3(9.5, 65, 1)]), 2.9, 12, svart)
	for k in 9:
		var w := k * TAU / 9.0 + 0.35
		if absf(cos(w)) > 0.86: continue
		var ut := Vector3(cos(w), 0, sin(w))
		var h := 6.0 + 7.0 * _s.randf()
		_stang(ut * 6.2 + Vector3.UP * 31.5, ut * 9.5 + Vector3.UP * (33.0 + h), 1.35, svart, BASALT, "spets", 0.0, 1.0)
	_lagg("ok", Transform3D(Basis(Vector3.FORWARD, 0.07).scaled(Vector3(11.5, 11.5, 11.5)), Vector3(0, 41.5, 0)), Color("bd8145"), BRONS)
	# Fyra kedjor spänner oket mot kraterväggen, högt ovanför golvet
	for k in 4:
		var w := (k + 0.5) * TAU / 4.0
		var ut := Vector2(cos(w), sin(w))
		var a := Vector3(ut.x * 11.4, 41.5, ut.y * 11.4)
		var b := _mark(ORREK + ut * 180.0) - m + Vector3.UP * 0.6
		_kedja(a, b, 7.0, 1.15)
		_lagg("ok", Transform3D(_axel(Vector3(-ut.y, 0, ut.x)) * Basis.from_scale(Vector3.ONE * 3.0), b), Color("8e6238"), BRONS)
	# Ånga ur krönet, synlig redan från Old Kettle
	_puff(_ram * Vector3(0, 37, 0), Color(0.95, 0.93, 0.91, 0.62), 30, 125.0, 27.0, 30.0, 0.5)
	_puff(_ram * Vector3(2, 35, 1), Color(0.42, 0.36, 0.36, 0.4), 12, 70.0, 14.0, 24.0, 1.1)
	for k in 12:
		var w := k * TAU / 12.0 + 0.2
		if absf(angle_difference(w, -PI * 0.5)) < 0.25: continue
		var r := 188.0 + _s.randf() * 26.0
		_puff(_mark(ORREK + Vector2(cos(w), sin(w)) * r), Color(0.78, 0.72, 0.7, 0.32), 5, 26.0 + _s.randf() * 18.0, 8.0, 20.0, 0.35)
	# En liten försöksränna: vattnet rinner ännu, formen intill har spruckit
	_lager = NARA
	for z: float in [-0.32, 0.32]:
		_bjalk(Vector3(8.2, 0.16, -9.0 + z), Vector3(13.6, 0.28, -10.6 + z), 0.09, 0.3, Color("a8713d"), BRONS)
	_bjalk(Vector3(8.2, 0.16, -9.0), Vector3(13.6, 0.28, -10.6), 0.55, 0.1, Color.WHITE, VATTEN)
	_lagg("klocka", Transform3D(Basis(Vector3(0, 0, 1), 1.9).scaled(Vector3.ONE * 0.36), Vector3(7.7, 0.24, -8.7)), Color("7b553a"), BRONS)
	_ram = Transform3D.IDENTITY
	_lager = GOLV
	var hallfarg := func(p: Vector2, r: float) -> Color:
		if p.distance_to(ORREK + Vector2(-14, 0)) < 3.8 or _s.randf() < (r - 14.0) / 16.0: return Color(0, 0, 0, 0)
		return Color("4b4244").lerp(Color("6e5c57"), _s.randf())
	_stenlaggning(ORREK, 7.4, 24.0, 1.5, hallfarg, BASALT, 0.5)
	_ut(230.0)

func _horn(k: PackedVector3Array, r: float, n: int, farg: Color) -> void:
	var forra := k[0]
	for i in range(1, n + 1):
		var t := float(i) / n
		var nasta := k[0].bezier_interpolate(k[1], k[2], k[3], t)
		var tjock := r * pow(1.0 - (t - 1.0 / n) * 0.93, 0.85)
		_stang(forra - (nasta - forra) * 0.12, nasta, tjock, farg.lightened(_s.randf() * 0.08), BASALT, "hexkona", 0.0, 1.25)
		if i % 4 == 0:
			_lagg("ring", Transform3D(_axel(nasta - forra) * Basis.from_scale(Vector3(tjock, tjock * 1.8, tjock) * 0.98), nasta), Color("b87d43"), BRONS)
		forra = nasta

## Bruksvägen genom kraterväggen. Oken bottnar i sluttningarna, aldrig i vägen.
func _orreks_klyfta() -> void:
	_borja("OrreksKlyfta")
	_ram = Transform3D.IDENTITY
	for d: Array in [[728.0, 21.0], [747.0, 25.0], [768.0, 22.0]]:
		_lager = FJARR
		var z: float = d[0]
		var r: float = d[1]
		var c := _mark(Vector2(0, z))
		var forra := c + Vector3(r, 0, 0)
		for k in range(1, 25):
			var t := PI * k / 24.0
			var nasta := c + Vector3(cos(t) * r, sin(t) * r * 1.08, 0)
			var mark := minf(_v.hojd(forra.x, z), _v.hojd(nasta.x, z))
			if maxf(forra.y, nasta.y) > mark - 1.2 and absf(nasta.x) < r * 0.97:
				_stang(forra, nasta + (nasta - forra) * 0.05, 0.62, Color("a06c3c"), BRONS)
				if k % 3 == 0:
					_stang(nasta, nasta + (nasta - forra).normalized() * 0.5, 0.86, Color("d19a55"), BRONS)
			forra = nasta
		var topp := c + Vector3.UP * r * 1.08
		for k in 6:
			_lank(topp - Vector3.UP * (0.9 + k * 0.62), Vector3.UP, 0.46, k)
		_klocka(topp - Vector3.UP * (4.5 + 1.42 * 1.5), 1.5, 0.0)
	# Tunna glödande sömmar i de branta sidorna. Inget ser ut som flytande lava på gångbar väg.
	_lager = GOLV
	for sida in [-1.0, 1.0]:
		for k in 7:
			var z := 716.0 + k * 10.5 + _s.randf() * 4.0
			var x: float = 17.0 * sida
			var forra := _mark(Vector2(x, z))
			for i in 13:
				x += sida * (1.5 + _s.randf())
				z += (_s.randf() - 0.5) * 2.6
				var nasta := _mark(Vector2(x, z))
				if nasta.distance_to(forra) > 0.1:
					_bjalk(forra, nasta, 0.34 + _s.randf() * 0.3, 0.2, Color("372d2d"), BASALT, 1.6)
				forra = nasta
		_puff(_mark(Vector2(31.0 * sida, 744.0)), Color(0.9, 0.86, 0.82, 0.36), 7, 24.0, 6.0, 15.0, 0.4)
	_ut(150.0)

# ---- Byggdelar ----
func _mark(p: Vector2) -> Vector3:
	return Vector3(p.x, _v.hojd(p.x, p.y), p.y)

## Bas med y längs riktningen. För en vågrät balk pekar x åt sidan och z lodrätt.
func _axel(d: Vector3) -> Basis:
	var y := d.normalized()
	var x := (Vector3.RIGHT if absf(y.y) > 0.995 else Vector3.UP).cross(y).normalized()
	return Basis(x, y, x.cross(y))

## x pekar ut från mitten, y upp och z längs omkretsen.
func _radial(w: float, r: float, y: float, s: Vector3) -> Transform3D:
	var b := Basis(Vector3.UP, -w)
	return Transform3D(Basis(b.x * s.x, b.y * s.y, b.z * s.z), Vector3(cos(w) * r, y, sin(w) * r))

func _bjalk(a: Vector3, b: Vector3, bredd: float, hog: float, farg: Color, typ: int, glod := 0.0) -> void:
	var d := b - a
	if d.length_squared() < 0.0001: return
	var q := _axel(d)
	_lagg("lada", Transform3D(Basis(q.x * bredd, d, q.z * hog), (a + b) * 0.5), farg, typ, 0.0, glod)

func _stang(a: Vector3, b: Vector3, r: float, farg: Color, typ: int, form := "rund", varv := 0.0, glod := 0.0) -> void:
	var d := b - a
	if d.length_squared() < 0.0001: return
	var q := _axel(d)
	_lagg(form, Transform3D(Basis(q.x * r, d, q.z * r), (a + b) * 0.5), farg, typ, varv, glod)

func _valv(a: Vector3, b: Vector3, stig: float, hojd_over_mark: float, tjock: float, bredd: float, n: int, farg: Color) -> void:
	var mark := a.y
	var f := func(t: float) -> Vector3: return a.lerp(b, t) + Vector3.UP * stig * sqrt(maxf(0.0, 1.0 - pow(2.0 * t - 1.0, 2.0)))
	# Mät från marken eftersom fästet a ligger ovanför den.
	var grund := _v.hojd(a.x, a.z)
	for i in n:
		var p: Vector3 = f.call(float(i) / n)
		var q: Vector3 = f.call(float(i + 1) / n)
		var ljus := farg.lightened(_s.randf() * 0.14).darkened(_s.randf() * 0.1)
		_bjalk(p, q + (q - p) * 0.04, bredd * 1.06, tjock, ljus, STEN)
		var golv := maxf((p.y + q.y) * 0.5, mark) + tjock * 0.3
		var h := grund + hojd_over_mark - golv
		if h > 0.12:
			var u := (b - a).normalized()
			_lagg("lada", Transform3D(Basis(u * (b - a).length() / n * 1.02, Vector3.UP * h, u.cross(Vector3.UP) * bredd * 0.94), Vector3((p.x + q.x) * 0.5, golv + h * 0.5, (p.z + q.z) * 0.5)), farg.darkened(0.05 + _s.randf() * 0.1), STEN)

func _lank(p: Vector3, d: Vector3, r: float, nr: int) -> void:
	var q := _axel(d)
	var n := q.x if nr % 2 == 0 else q.z
	var t := q.y
	_lagg("lank", Transform3D(Basis(t * r * 1.35, n * r, t.cross(n) * r), p), Color("80603f"), BRONS)

func _kedja(a: Vector3, b: Vector3, hang: float, r: float) -> void:
	var n := int(a.distance_to(b) / (r * 1.95))
	var f := func(t: float) -> Vector3: return a.lerp(b, t) - Vector3.UP * hang * 4.0 * t * (1.0 - t)
	for i in n:
		var p: Vector3 = f.call(float(i) / n)
		var q: Vector3 = f.call(float(i + 1) / n)
		_lank((p + q) * 0.5, q - p, r, i)

func _vimpel(p: Vector3, langs: Vector3, bredd: float, langd: float, farg: Color) -> void:
	var x := (langs * Vector3(1, 0, 1)).normalized()
	_lagg("vimpel", Transform3D(Basis(x * bredd, Vector3.DOWN * langd, x.cross(Vector3.DOWN)), p + Vector3.DOWN * langd * 0.5), farg, VIMPEL)

func _vimpellina(a: Vector3, b: Vector3, hang: float, antal: int, farger: Array[Color], lyktor: bool) -> void:
	var f := func(t: float) -> Vector3: return a.lerp(b, t) - Vector3.UP * hang * 4.0 * t * (1.0 - t)
	var forra := a
	for i in range(1, 13):
		var q: Vector3 = f.call(i / 12.0)
		_stang(forra, q, 0.028, Color("bfa67c"), TRA)
		forra = q
	for i in antal:
		var p: Vector3 = f.call((i + 1.0) / (antal + 1.0))
		_vimpel(p, b - a, 0.52, 0.7, farger[i % farger.size()])
	if lyktor:
		for i in 6:
			var p: Vector3 = f.call((i + 0.7) / 6.4)
			_lagg("klot", Transform3D(Basis.from_scale(Vector3(0.17, 0.23, 0.17)), p - Vector3.UP * 0.32), Color("ffc46a"), GLOD, 0.0, 1.15)
			_stang(p - Vector3.UP * 0.13, p - Vector3.UP * 0.06, 0.1, Color("a5733f"), BRONS)

## Ringar av låga hällar. En genomskinlig färg betyder att platsen ska lämnas fri.
func _stenlaggning(mitt: Vector2, r0: float, r1: float, steg: float, farg: Callable, typ := STEN, glod := 0.0) -> void:
	var r := r0
	var rad := 0
	while r < r1:
		var antal := maxi(5, int(TAU * r / (steg * 1.18)))
		for k in antal:
			var w := (k + 0.5 * (rad % 2) + (_s.randf() - 0.5) * 0.16) * TAU / antal
			var p := mitt + Vector2(cos(w), sin(w)) * r
			var f: Color = farg.call(p, r)
			if f.a < 0.5: continue
			var b := Basis(Vector3.UP, -w + (_s.randf() - 0.5) * 0.12)
			var t := Transform3D(Basis(b.x * steg * (0.84 + _s.randf() * 0.1), b.y * 0.1, b.z * TAU * r / antal * (0.84 + _s.randf() * 0.1)), _mark(p) + Vector3.UP * (_s.randf() * 0.012 - 0.012))
			_lagg("lada", t, f, typ, 0.0, glod)
		r += steg
		rad += 1

func _duk(f: Callable, nu: int, nw: int, farg: Color, mat: ShaderMaterial, rorlig: float, grans: float) -> void:
	_rensa_yta()
	var punkt: Array[Array] = []
	for i in nu + 1:
		for j in nw + 1:
			var u := float(i) / nu
			var w := float(j) / nw
			var p: Vector3 = f.call(u, w)
			var du: Vector3 = f.call(minf(u + 0.01, 1.0), w) - f.call(maxf(u - 0.01, 0.0), w)
			var dw: Vector3 = f.call(u, minf(w + 0.01, 1.0)) - f.call(u, maxf(w - 0.01, 0.0))
			var n := du.cross(dw).normalized()
			if n.y < 0.0: n = -n
			var c := Color(farg.r, farg.g, farg.b, clampf(rorlig * sin(u * PI) * sin(w * PI), 0.0, 1.0))
			punkt.append([p, n, Vector2(w, u), c])
	for i in nu:
		for j in nw:
			var a := i * (nw + 1) + j
			_trekant(punkt[a], punkt[a + 1], punkt[a + nw + 1])
			_trekant(punkt[a + 1], punkt[a + nw + 2], punkt[a + nw + 1])
	var nod := MeshInstance3D.new()
	nod.mesh = _klar_yta()
	nod.material_override = mat
	if grans > 0.0:
		nod.visibility_range_end = grans
		nod.visibility_range_end_margin = 10.0
	_plats.add_child(nod)

func _puff(p: Vector3, farg: Color, antal: int, hog: float, r: float, liv: float, under: float) -> void:
	_puffar.append([p, farg, antal, hog, r, liv, under])

## Ett färdigt föremål ur verkstaden. Måtten läses ur modellen: foten eller fästet hamnar på p.
func _rekvisita(namn: String, p: Vector3, yaw: float, hangande: bool) -> void:
	var fil := "res://verkstad/%s.glb" % namn
	if not ResourceLoader.exists(fil): return
	var scen := load(fil) as PackedScene
	if scen == null: return
	var nod := scen.instantiate() as Node3D
	if nod == null: return
	var ruta := AABB()
	var forsta := true
	for x in nod.find_children("*", "MeshInstance3D", true, false):
		var mi := x as MeshInstance3D
		var t := mi.transform
		var f := mi.get_parent()
		while f != null and f != nod:
			if f is Node3D: t = (f as Node3D).transform * t
			f = f.get_parent()
		var del := t * mi.get_aabb()
		ruta = del if forsta else ruta.merge(del)
		forsta = false
		mi.visibility_range_end = 95.0
		mi.visibility_range_end_margin = 8.0
	var hall := Node3D.new()
	hall.transform = Transform3D(Basis(Vector3.UP, yaw), p)
	nod.position = Vector3(-ruta.get_center().x, -ruta.end.y if hangande else -ruta.position.y, -ruta.get_center().z)
	hall.add_child(nod)
	_plats.add_child(hall)

# ---- Samla och rita ----
func _borja(namn: String) -> void:
	_plats = Node3D.new()
	_plats.name = namn
	add_child(_plats)
	_hog = {}
	_puffar = []
	_ram = Transform3D.IDENTITY

func _lagg(form: String, t: Transform3D, farg: Color, typ: int, varv := 0.0, glod := 0.0) -> void:
	var nyckel := "%s:%d" % [form, _lager]
	if not _hog.has(nyckel): _hog[nyckel] = [[], [], []]
	var h: Array = _hog[nyckel]
	h[0].append(_ram * t)
	h[1].append(Color(farg.r, farg.g, farg.b))
	h[2].append(Color(float(typ), varv, glod, _s.randf()))

func _ut(grans: float) -> void:
	for nyckel: String in _hog:
		var h: Array = _hog[nyckel]
		var lager := int(nyckel.get_slice(":", 1))
		var mm := _multimesh(_former[nyckel.get_slice(":", 0)], h[0].size())
		for i in mm.instance_count:
			mm.set_instance_transform(i, h[0][i])
			mm.set_instance_color(i, h[1][i])
			mm.set_instance_custom_data(i, h[2][i])
		var nod := MultiMeshInstance3D.new()
		nod.multimesh = mm
		nod.material_override = _yta_mat
		if lager != FJARR:
			nod.visibility_range_end = grans
			nod.visibility_range_end_margin = 12.0
		if lager == GOLV: nod.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_plats.add_child(nod)
	_ut_rok()
	_hog = {}
	_puffar = []

func _ut_rok() -> void:
	if _puffar.is_empty(): return
	var andel: float = [0.45, 0.75, 1.0][clampi(int(Val.v.grafik), 0, 2)]   # världsvyn får sitt grafikval först efter bygget
	var antal := 0
	for d in _puffar: antal += maxi(3, int(d[2] * andel))
	var mm := _multimesh(_former["kvad"], antal)
	var ruta := AABB(_puffar[0][0], Vector3.ZERO)
	var i := 0
	for d in _puffar:
		var n := maxi(3, int(d[2] * andel))
		var p: Vector3 = d[0]
		var hog: float = d[3]
		var r: float = d[4]
		var ut := hog * 0.8 + r * 2.0
		ruta = ruta.merge(AABB(p - Vector3(ut, r, ut), Vector3(ut * 2.0, hog + r * 2.5, ut * 2.0)))
		for k in n:
			mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * r), p))
			mm.set_instance_color(i, d[1])
			mm.set_instance_custom_data(i, Color((k + _s.randf() * 0.5) / n, hog, d[5], d[6]))
			i += 1
	var nod := MultiMeshInstance3D.new()
	nod.multimesh = mm
	nod.material_override = _rok_mat
	nod.custom_aabb = ruta   # skuggaren flyttar molnen långt från sina rötter
	nod.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_plats.add_child(nod)

func _multimesh(yta: Mesh, antal: int) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = yta
	mm.instance_count = antal
	return mm

func _material(kod: String) -> ShaderMaterial:
	var s := Shader.new()
	s.code = kod
	var m := ShaderMaterial.new()
	m.shader = s
	return m

# ---- Grundformer, alla i storlek ett ----
func _gor_former() -> void:
	_former["lada"] = _grundform(BoxMesh.new())
	for d: Array in [["rund", 1.0, 12], ["kona", 0.8, 12], ["spets", 0.0, 10]]:
		var c := CylinderMesh.new()
		c.bottom_radius = 1.0; c.top_radius = d[1]; c.height = 1.0
		c.radial_segments = d[2]; c.rings = 1
		_former[d[0]] = _grundform(c)
	var k := SphereMesh.new()
	k.radius = 1.0; k.height = 2.0; k.radial_segments = 10; k.rings = 5
	_former["klot"] = _grundform(k)
	for d: Array in [["ring", 0.9, 1.0, 28, 6], ["tunnring", 0.965, 1.0, 40, 5], ["ok", 0.84, 1.0, 32, 8], ["lank", 0.62, 1.0, 10, 4]]:
		var t := TorusMesh.new()
		t.inner_radius = d[1]; t.outer_radius = d[2]; t.rings = d[3]; t.ring_segments = d[4]
		_former[d[0]] = _grundform(t)
	var p := PrismMesh.new()
	p.size = Vector3(1, 1, 0.03)
	_former["vimpel"] = _grundform(p)
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	_former["kvad"] = _grundform(q)
	_former["hex"] = _svarv(PackedVector2Array([Vector2(1, -0.5), Vector2(1, 0.47), Vector2(0.88, 0.5), Vector2(0, 0.5)]), 6, true)
	_former["hexkona"] = _svarv(PackedVector2Array([Vector2(0, -0.5), Vector2(1, -0.5), Vector2(0.9, 0.5), Vector2(0, 0.56)]), 7, true)
	_former["klocka"] = _svarv(PackedVector2Array([Vector2(0.93, 0), Vector2(1, 0.03), Vector2(0.98, 0.1), Vector2(0.82, 0.35), Vector2(0.68, 0.7), Vector2(0.6, 1.05), Vector2(0.5, 1.28), Vector2(0.25, 1.4), Vector2(0, 1.42), Vector2(0, 1.3), Vector2(0.44, 1.2), Vector2(0.54, 1.0), Vector2(0.62, 0.7), Vector2(0.76, 0.35), Vector2(0.9, 0.06), Vector2(0.93, 0)]), 20, false)
	_former["gryta"] = _svarv(PackedVector2Array([Vector2(0, 0), Vector2(0.7, 0.06), Vector2(1.3, 0.35), Vector2(1.75, 0.95), Vector2(1.9, 1.5), Vector2(1.82, 1.95), Vector2(1.72, 2.1), Vector2(2.0, 2.2), Vector2(2.0, 2.32), Vector2(1.68, 2.3), Vector2(1.62, 2.05), Vector2(1.76, 1.5), Vector2(1.62, 1.0), Vector2(1.2, 0.48), Vector2(0.6, 0.2), Vector2(0, 0.15)]), 26, false, 0.24, TAU - 0.24)
	_former["skal"] = _svarv(PackedVector2Array([Vector2(0, 0), Vector2(0.5, 0.06), Vector2(0.85, 0.28), Vector2(1.0, 0.6), Vector2(1.06, 0.64), Vector2(0.94, 0.62), Vector2(0.8, 0.32), Vector2(0.45, 0.12), Vector2(0, 0.08)]), 16, false)
	_former["klump"] = _klumpform()

## Färgen fylls i så att instansens färg aldrig multipliceras med ett tomt fält.
func _grundform(m: PrimitiveMesh) -> ArrayMesh:
	var a := m.get_mesh_arrays()
	var horn: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var f := PackedColorArray()
	f.resize(horn.size())
	f.fill(Color.WHITE)
	a[Mesh.ARRAY_COLOR] = f
	var ut := ArrayMesh.new()
	ut.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return ut

## Svarvad profil. Utsidan följer kurvan nerifrån och upp, insidan uppifrån och ner.
func _svarv(prof: PackedVector2Array, n: int, kantig: bool, fran := 0.0, till := TAU) -> ArrayMesh:
	_rensa_yta()
	for i in n:
		var a := lerpf(fran, till, float(i) / n)
		var b := lerpf(fran, till, float(i + 1) / n)
		for j in prof.size() - 1:
			var p := prof[j]
			var q := prof[j + 1]
			if p.distance_squared_to(q) < 0.000001: continue
			var e := q - p
			var lut := Vector2(e.y, -e.x).normalized()
			var na := (a + b) * 0.5 if kantig else a
			var nb := (a + b) * 0.5 if kantig else b
			var n0 := Vector3(cos(na) * lut.x, lut.y, sin(na) * lut.x)
			var n1 := Vector3(cos(nb) * lut.x, lut.y, sin(nb) * lut.x)
			var h0 := [Vector3(cos(a) * p.x, p.y, sin(a) * p.x), n0, Vector2(float(i) / n, p.y), Color.WHITE]
			var h1 := [Vector3(cos(b) * p.x, p.y, sin(b) * p.x), n1, Vector2(float(i + 1) / n, p.y), Color.WHITE]
			var h2 := [Vector3(cos(b) * q.x, q.y, sin(b) * q.x), n1, Vector2(float(i + 1) / n, q.y), Color.WHITE]
			var h3 := [Vector3(cos(a) * q.x, q.y, sin(a) * q.x), n0, Vector2(float(i) / n, q.y), Color.WHITE]
			if p.x > 0.0001: _trekant(h0, h1, h2)
			if q.x > 0.0001: _trekant(h0, h2, h3)
	return _klar_yta()

func _klumpform() -> ArrayMesh:
	_rensa_yta()
	var ringar := 5
	var n := 7
	var pkt := PackedVector3Array()
	for i in ringar + 1:
		for j in n:
			var lat := PI * i / ringar - PI * 0.5
			var lon := (j + 0.5 * (i % 2)) * TAU / n
			var pol := i == 0 or i == ringar
			var r := 0.95 if pol else 0.8 + _s.randf() * 0.36
			pkt.append(Vector3(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon)) * r)
	for i in ringar:
		for j in n:
			var a := pkt[i * n + j]
			var b := pkt[i * n + (j + 1) % n]
			var c := pkt[(i + 1) * n + j]
			var d := pkt[(i + 1) * n + (j + 1) % n]
			for t: Array in [[a, b, c], [b, d, c]]:
				var normal: Vector3 = (t[1] - t[0]).cross(t[2] - t[0])
				if normal.length_squared() < 0.000001: continue
				normal = normal.normalized()
				if normal.dot(t[0] + t[1] + t[2]) < 0.0: normal = -normal
				_trekant([t[0], normal, Vector2.ZERO, Color.WHITE], [t[1], normal, Vector2.ZERO, Color.WHITE], [t[2], normal, Vector2.ZERO, Color.WHITE])
	return _klar_yta()

func _rensa_yta() -> void:
	_pv = PackedVector3Array()
	_pn = PackedVector3Array()
	_pu = PackedVector2Array()
	_pc = PackedColorArray()

## Hörn: [plats, normal, uv, färg]. Godot ritar framsidan medurs, så ordningen väljs efter normalen.
func _trekant(a: Array, b: Array, c: Array) -> void:
	var pa: Vector3 = a[0]
	var pb: Vector3 = b[0]
	var pc: Vector3 = c[0]
	var na: Vector3 = a[1]
	var nb: Vector3 = b[1]
	var nc: Vector3 = c[1]
	var ordning: Array[Array] = [a, b, c]
	if (pc - pa).cross(pb - pa).dot(na + nb + nc) < 0.0:
		ordning = [a, c, b]
	for h in ordning:
		_pv.append(h[0])
		_pn.append(h[1])
		_pu.append(h[2])
		_pc.append(h[3])

func _klar_yta() -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = _pv
	a[Mesh.ARRAY_NORMAL] = _pn
	a[Mesh.ARRAY_TEX_UV] = _pu
	a[Mesh.ARRAY_COLOR] = _pc
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m

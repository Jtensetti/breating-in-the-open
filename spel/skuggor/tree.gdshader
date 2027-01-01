shader_type spatial;
render_mode cull_back, skip_vertex_transform;
stencil_mode write, 1;   // leaves ask the outline to pass them by
#include "res://skuggor/ljus.gdshaderinc"
// Every standing tree. Crowns come from bygg::Nat::soften with normals that
// follow the whole mass, so light rolls round them. The leaves are painted on
// and break the outline, and the same gaps let sun flecks through to the ground.
//   CUSTOM0 sway per metre and height of the rigid base. CUSTOM1 pigment.
//   UV.y    5 foliage, 5.25 a crown, anything else wood
global uniform vec2 vind;
global uniform float rorelse;
global uniform vec4 nedfall;        // snow or ash, see atmosphere.gd
global uniform sampler2D leaves : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 pigment;
varying vec3 stock;                 // position on the tree, in metres
varying vec3 facing;                // the normal before the tree was turned
varying vec2 plats;
varying float leafy;
varying float crown;

void vertex() {
	leafy = step(4.9, UV.y) * step(UV.y, 5.5);
	crown = leafy * step(5.1, UV.y);
	vec3 p = VERTEX;
	float seed = COLOR.a;
	bool grove = CUSTOM0.x > 0.0;
	float base = grove ? CUSTOM0.y : 0.5;
	float flex = grove ? CUSTOM0.x : 0.018 * leafy;
	float h = max(0.0, VERTEX.y - base);
	vec3 breeze = vec3(vind.x, 0.0, vind.y) * mat3(MODEL_MATRIX) / max(length(MODEL_MATRIX[0].xyz), 0.001);
	float phase = dot(MODEL_MATRIX[3].xz, vec2(0.22, 0.13)) + seed * 1.6;
	float gust = 0.62 + 0.29 * sin(TIME * 1.7 + phase - h * 0.37) + 0.09 * sin(TIME * 3.8 + phase + VERTEX.x * 2.3 + h);
	vec2 lean = breeze.xz * (flex * gust * rorelse);
	p.xz += lean * h;
	if (grove) {
		// Vary crown spread and lean while leaving the trunk footprint in place.
		float shape = seed - 0.5;
		p.xz += shape * (VERTEX.xz * vec2(0.24, -0.15) * smoothstep(0.0, 2.5, h) + vec2(0.055, 0.031) * h);
	}
	stock = VERTEX * length(MODEL_MATRIX[0].xyz) + seed * 7.0;
	facing = NORMAL;
	pigment = lin(CUSTOM1.rgb * mix(vec3(1.0), COLOR.rgb, leafy));
	// The bole darkens into the ground and under the boughs.
	pigment *= mix(mix(vec3(0.50, 0.50, 0.62), vec3(1.0), smoothstep(-0.1, 1.3, VERTEX.y)), vec3(1.0), leafy);
	plats = nara_plats(MODEL_MATRIX, p);
	VERTEX = (MODELVIEW_MATRIX * vec4(p, 1.0)).xyz;
	NORMAL = normalize(mat3(MODELVIEW_MATRIX) * NORMAL);
}

// A crown turns slowly from the sun. Light leaks through the thin side.
vec3 canopy(vec3 n, vec3 l, vec3 eye, float open, vec3 colour, mat4 view) {
	float lit = smoothstep(-0.35, 0.75, dot(n, l)) * mix(0.45, 1.0, open);
	float toward = pow(clamp(dot(-eye, l), 0.0, 1.0), 4.0);
	vec3 warm = mix(vec3(0.94, 1.0, 0.62), vec3(1.0), lit);
	float up = dot(n, view[1].xyz) * 0.5 + 0.5;
	return (lit * 1.05 * warm + vec3(0.9, 1.0, 0.42) * toward * 0.45) * colour / PI + (1.0 - lit) * mix(markstuds, himmelsken, up);
}

void fragment() {
	vec3 f = pigment;
	vec3 n = normalize(NORMAL);
	if (IN_SHADOW_PASS) {
		// One look at the leaves from above is enough for flecks on the ground.
		if (crown > 0.5 && texture(leaves, stock.xz * 0.36 + 0.37).a < 0.30) { discard; }
	} else if (crown > 0.5) {
		vec3 w = facing * facing;
		w *= w;
		w /= w.x + w.y + w.z;
		vec3 q = stock * 0.36;
		vec4 a = texture(leaves, q.zy), b = texture(leaves, q.xz + 0.37), c = texture(leaves, q.xy + 0.71);
		vec4 leaf = a * w.x + b * w.y + c * w.z;
		float rim = 1.0 - abs(dot(n, VIEW));
		// Gaps stay small inside the mass and open toward the outline.
		if (leaf.a < 0.16 + 0.62 * smoothstep(0.50, 0.97, rim)) { discard; }
		vec3 tilt = vec3(0.0, a.g - 0.5, a.r - 0.5) * w.x + vec3(b.r - 0.5, 0.0, b.g - 0.5) * w.y + vec3(c.r - 0.5, c.g - 0.5, 0.0) * w.z;
		n = normalize(n + mat3(VIEW_MATRIX) * tilt * 1.25);
		f *= 0.62 + 0.80 * leaf.b;
		f = mix(f, f * vec3(1.18, 1.06, 0.72), smoothstep(0.55, 0.95, leaf.b));
	} else if (leafy < 0.5) {
		vec2 bark = vec2(stock.x + stock.z * 0.7, stock.y * 0.22);
		f *= 0.72 + 0.60 * texture(penslar, bark.yx * 0.9).r;
	} else {
		f = penslat(f, vec2(stock.x + stock.z * 0.7, stock.y) * 0.45, 0.2);
	}
	if (nedfall.a > 0.0) {
		float up = (INV_VIEW_MATRIX * vec4(n, 0.0)).y;
		float drift = texture(penslar, plats * 0.19).g - 0.5;
		f = mix(f, lin(nedfall.rgb), smoothstep(0.18, 0.52, up + drift * 0.42) * nedfall.a);
	}
	NORMAL = n;
	ALBEDO = ute(f, plats);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
#ifdef FAR
	vec3 sun = mat3(VIEW_MATRIX) * sunward;
	ALBEDO = both(ALBEDO, leafy < 0.5 ? malat(n, sun, 1.0, sunlight * PI, true, VIEW_MATRIX) : canopy(n, sun, VIEW, 1.0, sunlight * PI, VIEW_MATRIX));
#endif
}

#ifndef FAR
void light() {
	if (leafy < 0.5 || !LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += malat(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
	} else {
		DIFFUSE_LIGHT += canopy(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, VIEW_MATRIX);
	}
}
#endif

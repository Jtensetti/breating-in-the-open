// Shared soft light: a surface turns slowly away from the sun, as in a painting.
vec3 lin(vec3 c) { c = max(c, vec3(0.0)); c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 0.92); return pow(c * 0.95 + 0.035, vec3(1.44)); }
float mjukt(float d) { return smoothstep(-0.25, 0.85, d); }

// Set by skript/atmosphere.gd. The first three default to zero, so a scene
// without the sky gets no fill, cloud shade or night tint.
global uniform vec3 himmelsken;     // open sky reaching a shaded surface from above
global uniform vec3 markstuds;      // sunlit ground reaching it from below
global uniform vec4 molnskugga;     // xy drift, z strength of the cloud shade, w night
// A 32-bit coordinate 350 km out has steps of three centimetres. Patterns
// count from this nearby survey mark instead, so brushwork stays as fine in
// Saltglass as at Kite's End. It moves once in some fifty kilometres.
global uniform vec2 nollpunkt;
global uniform sampler2D penslar : filter_linear_mipmap_anisotropic, repeat_enable;
vec2 nara_plats(mat4 model, vec3 v) { return (mat3(model) * v).xz + (model[3].xz - nollpunkt); }

// The sun lays down two tones with a short, warm passage between them.
// Shade is painted with sky from above and ground from below, never with grey.
vec3 malat(vec3 n, vec3 l, float open, vec3 colour, bool sun, mat4 view) {
	float d = dot(n, l);
	if (!sun) { return mjukt(d) * open * colour / PI; }
	float lit = mix(mjukt(d), smoothstep(0.0, 0.40, d), 0.6) * open;
	float passage = lit * (1.0 - lit) * 4.0;
	vec3 warm = mix(vec3(1.0), vec3(1.24, 0.90, 0.72), passage * 0.6);
	float up = dot(n, view[1].xyz) * 0.5 + 0.5;
	// Even a surface that looks straight up catches some light off sunlit ground.
	return lit * warm * colour / PI + (1.0 - lit) * mix(markstuds, himmelsken, up * 0.78);
}

// Turns a painted height in metres into light and shade, without another texture.
// `v` is the point seen from the camera. Call it outside any branch.
vec3 bumped(vec3 n, vec3 v, float h) {
	vec3 dx = dFdx(v), dy = dFdy(v);
	vec3 a = cross(dy, n), b = cross(n, dx);
	float area = dot(dx, a);
	vec3 tilt = (dFdx(h) * a + dFdy(h) * b) * sign(area);
	// A pixel on a distant slope spans metres. Hold the tilt to some forty degrees.
	tilt *= min(1.0, 0.85 * abs(area) / max(length(tilt), 1e-9));
	return normalize(abs(area) * n - tilt);
}

// The renderer draws everything twice when the sun casts shadows. Land past
// their reach is drawn once by a copy of its shader with FAR defined, which
// lights itself from these three. huvud.gd makes the copy and sets the values.
#ifdef FAR
render_mode unshaded;
global uniform vec3 sunward;        // toward the sun, in world space
global uniform vec3 sunlight;       // linear colour times energy
global uniform vec3 skylight;       // the flat ambient, linear
// Near land gets its sun in a second pass, and this renderer adds the two after
// encoding them for the screen. Add them the same way, or snow goes grey at the seam.
vec3 both(vec3 albedo, vec3 sun) {
	return pow(pow(albedo * skylight, vec3(0.4545)) + pow(albedo * max(sun, vec3(0.0)), vec3(0.4545)), vec3(2.2));
}
#endif

// Passing clouds dim the land in wide, soft patches. After dark the eye keeps
// shape and loses hue, so moonlit leaves go grey while a lamp still reads warm.
vec3 ute(vec3 f, vec2 xz) {
	float c = textureLod(penslar, xz * 0.0019 + molnskugga.xy, 0.0).g;
	f *= mix(vec3(1.0), vec3(0.62, 0.66, 0.80), smoothstep(0.52, 0.72, c) * molnskugga.z);
	return mix(f, dot(f, vec3(0.3, 0.59, 0.11)) * vec3(0.54, 0.65, 0.92), molnskugga.w * 0.72);
}

// Broken brushwork. Tone varies within a hue and leans warm or cool, so the
// mean stays with the pigment. Mipmaps settle it to flat colour far away.
vec3 penslat(vec3 f, vec2 q, float strength) {
	vec3 s = texture(penslar, q).rgb - 0.5;
	f *= 1.0 + s.r * strength;
	return f * mix(vec3(1.0), vec3(1.10, 1.0, 0.84), s.b * strength * 1.6);
}

// The town house nearest the traveller, set by roomlight() in lib.rs. Daylight
// comes in at the walls, lies on the floor inside them and fades toward the
// middle. A wall with a window in it is darker than what the window lights.
global uniform vec4 room_at;        // middle of the ground floor, w its turn
global uniform vec4 room_size;      // half width, half depth, height, w on or off
global uniform float lampor;        // how far the lamps behind the windows are lit
bool within(vec3 p, float slack) {
	vec3 q = p - room_at.xyz;
	float s = sin(room_at.w), c = cos(room_at.w);
	vec2 wall = room_size.xy + slack - abs(vec2(c * q.x - s * q.z, c * q.z + s * q.x));
	return room_size.w > 0.5 && min(wall.x, wall.y) > 0.0 && q.y > -0.3 && q.y < room_size.z + 0.3;
}
// What the walls throw back of the evening lamp, so nobody in the room is a black shape.
vec3 bounce(vec3 p) { return within(p, 0.0) ? vec3(0.30, 0.205, 0.135) * lampor : vec3(0.0); }
vec3 indoors(vec3 p, vec3 n) {
	vec3 q = p - room_at.xyz;
	float s = sin(room_at.w), c = cos(room_at.w);
	vec2 wall = room_size.xy - abs(vec2(c * q.x - s * q.z, c * q.z + s * q.x));
	float away = min(wall.x, wall.y);
	if (room_size.w < 0.5 || away < 0.16 || q.y < -0.3 || q.y > room_size.z + 0.3) { return vec3(1.0); }
	float lit = exp(-max(away - 0.5, 0.0) * 0.42);
	float upright = 1.0 - abs(n.y);
	lit = mix(lit, 0.30 + 0.25 * lit, upright * step(away, 0.6));
	lit *= 1.0 - 0.45 * clamp(-n.y, 0.0, 1.0);
	lit *= 1.0 + 0.45 * clamp(n.y, 0.0, 1.0);
	return mix(vec3(0.15, 0.17, 0.27), vec3(0.86, 0.98, 1.20), lit);
}

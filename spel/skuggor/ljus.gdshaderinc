// Gemensamt mjukt ljus: ytan vänder sig sakta bort från solen, som i en målning.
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
	return lit * warm * colour / PI + (1.0 - lit) * mix(markstuds, himmelsken, up);
}

// The renderer draws everything twice when the sun casts shadows. Land past
// their reach is drawn once by a copy of its shader with FAR defined, which
// lights itself from these three. huvud.gd makes the copy and sets the values.
#ifdef FAR
render_mode unshaded;
global uniform vec3 sunward;        // toward the sun, in world space
global uniform vec3 sunlight;       // linear colour times energy
global uniform vec3 skylight;       // the flat ambient, linear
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

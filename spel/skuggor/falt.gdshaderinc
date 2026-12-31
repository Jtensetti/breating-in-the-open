// The outline of a wet, burnt or frozen patch. A cell runs on into a
// neighbour of its own kind and breaks up along every other side.
float falt_grain(vec2 p) {
	vec2 c = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(c, vec2(12.7, 31.1)), dot(c + vec2(1.0, 0.0), vec2(12.7, 31.1)),
		dot(c + vec2(0.0, 1.0), vec2(12.7, 31.1)), dot(c + vec2(1.0), vec2(12.7, 31.1)))) * 4375.85);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}
// Distance in from the nearest open side, 0 at the edge and 1 in the middle.
// The channel holds four bits, see surface::sides.
float falt_edge(vec2 uv, float channel) {
	int same = int(round((channel * 255.0 - 140.0) / 7.0));
	float d = 1.0;
	if ((same & 1) == 0) { d = min(d, uv.y * 2.0); }
	if ((same & 2) == 0) { d = min(d, (1.0 - uv.x) * 2.0); }
	if ((same & 4) == 0) { d = min(d, (1.0 - uv.y) * 2.0); }
	if ((same & 8) == 0) { d = min(d, uv.x * 2.0); }
	// Round the corner between two open sides.
	vec2 q = abs(uv * 2.0 - 1.0);
	bvec2 open = bvec2((same & (uv.x < 0.5 ? 8 : 2)) == 0, (same & (uv.y < 0.5 ? 1 : 4)) == 0);
	if (open.x && open.y) { d = min(d, 1.0 - length(pow(q, vec2(1.6)))); }
	return d;
}

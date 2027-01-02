shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, skip_vertex_transform;
// Flocks that wheel over the country by day. Each owns a place in the world.
// The box wraps round the camera, as the motes do, so nothing has to respawn.
//   INSTANCE_CUSTOM  place of the flock, and the turn of its circle
//   COLOR            place of the bird in the flock, and its own rhythm
uniform float day = 1.0;
const vec3 BOX = vec3(760.0, 150.0, 760.0);
varying vec3 tone;

void vertex() {
	vec4 s = INSTANCE_CUSTOM;
	float turn = (s.w > 0.5 ? 1.0 : -1.0) * TIME * (0.10 + 0.05 * s.x) + s.w * 40.0;
	vec3 centre = s.xyz * BOX + vec3(cos(turn), 0.0, sin(turn)) * (38.0 + 30.0 * s.z);
	centre = mod(centre - CAMERA_POSITION_WORLD + BOX * vec3(0.5, 0.30, 0.5), BOX) - BOX * vec3(0.5, 0.30, 0.5);
	float away = length(centre.xz);
	float size = 1.25 * day * smoothstep(25.0, 60.0, away) * (1.0 - smoothstep(300.0, 375.0, away));
	vec3 ahead = vec3(-sin(turn), 0.0, cos(turn)) * (s.w > 0.5 ? 1.0 : -1.0);
	vec3 side = vec3(ahead.z, 0.0, -ahead.x);
	// A loose wedge that never holds quite still.
	vec3 seat = (COLOR.rgb - 0.5) * vec3(26.0, 9.0, 20.0) + sin(TIME * 0.5 + COLOR.a * 60.0) * vec3(0.9, 0.6, 0.7);
	float beat = TIME * (6.5 + 2.0 * COLOR.a) + COLOR.a * 50.0;
	float glide = smoothstep(0.1, 0.5, sin(TIME * 0.45 + COLOR.a * 9.0));
	vec3 p = VERTEX;
	p.y += abs(p.x) * mix(sin(beat - abs(p.x) * 0.7) * 0.75, 0.16, glide);
	vec3 at = centre + side * (seat.x + p.x * size) + ahead * (seat.z + p.z * size) + vec3(0.0, seat.y + p.y * size, 0.0);
	tone = mix(vec3(0.045, 0.05, 0.075), vec3(0.55, 0.57, 0.60), step(0.55, s.x) * (1.0 - 0.7 * step(0.75, abs(p.x))));
	VERTEX = (VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD + at, 1.0)).xyz;
}
void fragment() { ALBEDO = tone; }

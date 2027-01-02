shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform, fog_disabled;
// Falling rain in a box around the camera. Each drop owns a column in the
// world, so the shower stands still while the traveller walks through it.
global uniform vec2 vind;
uniform vec2 blown;                    // the way travelled, see atmosphere.gd
global uniform vec3 himmelsken;
// One texel per metre, black under a roof. The same mask dries the ground.
uniform sampler2D rain_mask : filter_nearest, repeat_disable, hint_default_white;
uniform vec3 rain_frame;               // corner of the mask, then its side in metres
uniform float amount = 0.0;
const float BOX = 18.0;
const float FALL = 15.0;
varying vec2 uv;
varying float seen;

void vertex() {
	vec4 s = INSTANCE_CUSTOM;
	vec3 way = vec3(vind.x * 4.5, -FALL * (0.85 + 0.3 * s.w), vind.y * 4.5);
	// TIME wraps once an hour. One jump of a drop then goes unnoticed.
	vec3 at = mod(s.xyz * BOX + vec3(blown.x * 18.0, way.y * TIME, blown.y * 18.0) - CAMERA_POSITION_WORLD, BOX) - BOX * 0.5;
	vec3 world = CAMERA_POSITION_WORLD + at;
	vec2 cell = (world.xz - rain_frame.xy) / max(rain_frame.z, 1.0);
	bool near = rain_frame.z > 1.0 && all(greaterThan(cell, vec2(0.0))) && all(lessThan(cell, vec2(1.0)));
	float open = near ? step(0.5, textureLod(rain_mask, cell, 0.0).r) : 1.0;
	float away = length(at);
	seen = open * step(s.w, amount) * smoothstep(0.8, 2.0, away) * (1.0 - smoothstep(BOX * 0.34, BOX * 0.5, away));
	vec3 fall = normalize(way);
	vec3 side = normalize(cross(fall, at));
	uv = VERTEX.xy;
	// Far drops are drawn a little wider, or they fall between the pixels.
	world += (fall * VERTEX.y * 0.30 + side * VERTEX.x * (0.005 + 0.0011 * away)) * step(0.01, seen);
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
}
void fragment() {
	ALBEDO = vec3(0.62, 0.71, 0.80) * (0.25 + 0.75 * smoothstep(0.0, 0.10, himmelsken.b)) + himmelsken;
	ALPHA = seen * 0.50 * (1.0 - abs(uv.x)) * (1.0 - uv.y * uv.y);
}

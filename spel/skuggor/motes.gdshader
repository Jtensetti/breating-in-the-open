shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform, fog_disabled;
// Seed fluff and dust by day, a few slow insects over the grass after dark.
// Each speck owns a place in the world. The box wraps around the camera, so
// they stay put when the traveller moves and never need respawning.
// They are finer than anything that can be picked up, and leave no trail.
global uniform vec2 vind;
uniform vec3 drift = vec3(0.0);        // metres travelled with the wind
uniform vec3 sun = vec3(0.0, 1.0, 0.0);
uniform vec3 dust : source_color = vec3(1.0, 0.90, 0.68);
uniform float day = 1.0;
uniform float amount = 1.0;
uniform float lit = 0.0;               // snow and ash show in any light
const float BOX = 20.0;
varying vec2 uv;
varying vec4 tone;

void vertex() {
	vec4 s = INSTANCE_CUSTOM;
	bool insect = s.w > 0.80;
	vec3 home = s.xyz * BOX;
	vec3 wander = vec3(sin(TIME * 0.31 + s.w * 90.0), sin(TIME * 0.47 + s.x * 70.0) * 0.6, cos(TIME * 0.37 + s.y * 80.0));
	home += insect ? wander * 1.5 : drift + wander * 0.25;
	vec3 at = mod(home - CAMERA_POSITION_WORLD, BOX) - BOX * 0.5;
	float away = length(at);
	float fade = smoothstep(0.9, 2.4, away) * (1.0 - smoothstep(BOX * 0.30, BOX * 0.49, away));
	float size = (0.022 + 0.030 * s.y * s.y) * (1.0 + 0.5 * lit);
	vec3 colour = dust;
	float light;
	if (insect) {
		float pulse = pow(0.5 + 0.5 * sin(TIME * (0.5 + s.x * 0.5) + s.z * 40.0), 3.0);
		// Insects keep close to the ground the camera travels over.
		light = pulse * (1.0 - day) * 0.9 * (1.0 - smoothstep(-0.6, 0.6, at.y));
		colour = vec3(0.86, 0.95, 0.42);
		size = 0.05;
	} else {
		// Dust shows where the sun passes through it toward the eye.
		float toward = pow(clamp(dot(normalize(at), sun) * 0.5 + 0.5, 0.0, 1.0), 5.0);
		light = mix((0.22 + 0.78 * toward) * day, 0.35 + 0.55 * day, lit);
	}
	tone = vec4(colour, light * fade * amount);
	uv = VERTEX.xy;
	vec3 v = (VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD + at, 1.0)).xyz;
	v.xy += VERTEX.xy * size * step(0.004, tone.a);
	VERTEX = v;
}
void fragment() {
	float r = length(uv);
	ALBEDO = tone.rgb;
	ALPHA = ((1.0 - smoothstep(0.0, 1.0, r)) * 0.45 + (1.0 - smoothstep(0.15, 0.42, r)) * 0.55) * tone.a;
}

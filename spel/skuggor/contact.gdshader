shader_type spatial;
render_mode unshaded, blend_mul, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A box stands around every foot, wall and trunk. What is drawn inside it gets
// darker toward the line where the thing meets the ground. See contact.rs.
uniform sampler2D drawn : hint_depth_texture, filter_nearest, repeat_disable;
varying flat vec3 middle;
varying flat vec3 east;
varying flat vec3 south;
varying flat vec3 upward;
varying flat vec4 form;    // half size, radius, width of the shade
varying flat vec3 lie;     // rise per metre along both sides, strength

void vertex() {
	form = INSTANCE_CUSTOM;
	lie = COLOR.rgb;
	mat3 turn = mat3(MODELVIEW_MATRIX);
	east = turn[0]; upward = turn[1]; south = turn[2];
	middle = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec2 side = max(form.xy, vec2(form.z)) + form.w;
	VERTEX *= vec3(side.x * 2.0, 2.0 + 2.0 * dot(abs(lie.xy), side), side.y * 2.0);
}

void fragment() {
	vec4 p = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, texture(drawn, SCREEN_UV).r) * 2.0 - 1.0, 1.0);
	vec3 seen = p.xyz / p.w;
	vec3 d = seen - middle;
	vec2 q = vec2(dot(d, east), dot(d, south));
	float h = dot(d, upward) - dot(q, lie.xy);
	vec2 over = abs(q) - form.xy;
	float away = form.z > 0.0 ? length(q) - form.z : length(max(over, 0.0)) + min(max(over.x, over.y), 0.0);
	float near = 1.0 - clamp(away / form.w, 0.0, 1.0);
	float low = 1.0 - smoothstep(0.05, 0.75, abs(h));
	vec3 across = dFdx(seen), down = dFdy(seen);
	float face = dot(normalize(cross(down, across)), upward);
	float a = near * near * low * smoothstep(-0.35, 0.1, face) * lie.z * (1.0 - smoothstep(26.0, 40.0, -seen.z));
	ALBEDO = mix(vec3(1.0), vec3(0.50, 0.46, 0.60), a);
}

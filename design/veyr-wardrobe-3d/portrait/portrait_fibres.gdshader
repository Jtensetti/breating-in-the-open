shader_type spatial;
render_mode cull_disabled, world_vertex_coords, diffuse_burley, specular_schlick_ggx;

// Keep the glTF atlas, vertex dye and coverage test, including the dark root.
uniform sampler2D fibre_atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform float alpha_cutoff = 0.42;
uniform float dry_roughness = 0.76;
uniform vec4 response = vec4(0.0); // absorption, water film, frost affinity, char affinity
uniform vec4 veyr_weather = vec4(0.0); // wet, frost, snow, char
uniform float dirt = 0.0;
uniform vec3 wind_offset_world = vec3(0.0);
uniform bool per_card_scale = false;
uniform float fallback_scale = 0.0;
varying float upward;

void vertex() {
	// UV rows 0.002, 0.500 and 0.998 label root, middle and tip.
	// Use a small tolerance for vertex compression around 0.5.
	float tip = smoothstep(0.501, 0.997, UV.y);
	float span = per_card_scale ? UV2.x : fallback_scale;
	vec3 normal_world = NORMAL / max(length(NORMAL), 0.00001);
	// Remove only the inward component. The projection cannot extend the offset.
	vec3 bend = wind_offset_world - normal_world * min(0.0, dot(wind_offset_world, normal_world));
	VERTEX += bend * tip * clamp(span, 0.0, 1.0);
	upward = smoothstep(0.0, 0.85, normal_world.y);
}

void fragment() {
	vec4 strand = texture(fibre_atlas, UV) * COLOR;
	ALPHA = strand.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_cutoff;
	float absorbed = veyr_weather.x * response.x;
	float film = veyr_weather.x * response.y;
	float ice = veyr_weather.y * response.z;
	float snow = veyr_weather.z * response.z * upward;
	float ash = veyr_weather.w * response.w;
	float cover = clamp(max(0.65 * ice, 0.85 * snow), 0.0, 1.0);
	vec3 dye = strand.rgb * (1.0 - 0.36 * absorbed - 0.10 * film);
	dye = mix(dye, vec3(0.13, 0.092, 0.059), dirt * 0.42 * max(response.x, response.z));
	dye = mix(dye, vec3(0.026, 0.018, 0.013), ash * 0.85);
	ALBEDO = mix(dye, vec3(0.68, 0.79, 0.87), cover);
	ROUGHNESS = mix(mix(dry_roughness, 0.24, film * 0.8), 0.83, max(ash, cover));
	METALLIC = 0.0;
}

shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Opaque, vertex-dyed surfaces only. Special authored shaders remain intact.
// Texture is linear data: tangent normal XY, roughness perturbation, dye variation.
uniform sampler2D microstructure : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_repeats = 1.0;
uniform float base_roughness = 0.66;
uniform float base_metallic = 0.0;
uniform float relief = 0.0;
uniform float dye_variation = 0.0;
uniform vec4 reaction_a = vec4(0.0); // absorption, water film, frost, char
uniform float corrosion_affinity = 0.0;
uniform int detail_tier = 0; // 0 close, 1 mid, 2 far / no UV
// Explicit indices agree on every surface of a single GeometryInstance3D.
instance uniform vec4 veyr_weather : instance_index(0) = vec4(0.0); // wet, frost, snow, char
instance uniform vec2 veyr_wear : instance_index(1) = vec2(0.0); // dirt, corrosion

// Begin resident uniforms
uniform int resident_layer = 0;
instance uniform vec3 resident_cloth : instance_index(2) = vec3(1.0);
instance uniform vec3 resident_trim : instance_index(3) = vec3(1.0);
instance uniform vec3 resident_hair : instance_index(4) = vec3(1.0);
// End resident uniforms
void fragment() {
	vec3 base = COLOR.rgb;
	// Begin resident gain
	vec3 gain = resident_layer == 1 ? resident_cloth : (resident_layer == 2 ? resident_trim : (resident_layer == 3 ? resident_hair : vec3(1.0)));
	base = clamp(base * gain, vec3(0.0), vec3(1.0));
	// End resident gain
	float rough = base_roughness;
	float metallic = base_metallic;
	if (detail_tier < 2) {
		vec4 detail = texture(microstructure, UV * tile_repeats);
		base = clamp(base * (1.0 + (detail.a - 0.5) * 2.0 * dye_variation), vec3(0.0), vec3(1.0));
		rough += (detail.b - 0.5) * 0.18;
		if (detail_tier == 0) {
			vec2 normal_xy = detail.rg * 2.0 - 1.0;
			NORMAL_MAP = vec3(detail.rg, 0.5 + 0.5 * sqrt(max(0.0, 1.0 - dot(normal_xy, normal_xy))));
			NORMAL_MAP_DEPTH = relief * (1.0 - 0.65 * veyr_weather.y);
		}
	}
	float wet = clamp(veyr_weather.x, 0.0, 1.0);
	float absorption = wet * reaction_a.x;
	float film = wet * reaction_a.y;
	float frost = clamp(veyr_weather.y * reaction_a.z, 0.0, 1.0);
	float snow = clamp(veyr_weather.z * reaction_a.z, 0.0, 1.0);
	float char_amount = clamp(veyr_weather.w * reaction_a.w, 0.0, 1.0);
	float corrosion = clamp(veyr_wear.y * corrosion_affinity, 0.0, 1.0);
	float dirt = clamp(veyr_wear.x, 0.0, 1.0) * max(reaction_a.x, reaction_a.z);
	base *= 1.0 - 0.36 * absorption - 0.10 * film;
	base = mix(base, vec3(0.13, 0.092, 0.059), dirt * 0.42);
	base = mix(base, vec3(0.12, 0.045, 0.016), corrosion * 0.75);
	base = mix(base, vec3(0.026, 0.018, 0.013), char_amount * 0.85);
	float cover = clamp(max(frost * 0.65, snow * 0.85), 0.0, 1.0);
	base = mix(base, vec3(0.68, 0.79, 0.87), cover);
	rough = mix(rough, 0.24, film * 0.8);
	rough = mix(rough, 0.83, max(max(char_amount, corrosion), cover));
	metallic *= 1.0 - max(cover, corrosion * 0.85);
	ALBEDO = base;
	ROUGHNESS = clamp(rough, 0.05, 0.98);
	METALLIC = clamp(metallic, 0.0, 1.0);
}

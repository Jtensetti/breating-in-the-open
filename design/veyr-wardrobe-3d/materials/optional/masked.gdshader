shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Experimental adapter for flat-dyed, opaque two- or three-profile triangles only.
uniform sampler2D main_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D accent_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D third_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_third = false;
uniform vec3 dye_c;
uniform vec3 dye_d;
uniform vec4 third_surface;
uniform vec4 third_reaction;
uniform vec2 third_repeats_corrosion;
uniform vec3 dye_a;
uniform vec3 dye_b;
uniform vec4 main_surface;
uniform vec4 accent_surface;
uniform vec4 main_reaction;
uniform vec4 accent_reaction;
uniform vec4 repeats_corrosion;
instance uniform vec4 veyr_weather : instance_index(0) = vec4(0.0);
instance uniform vec2 veyr_wear : instance_index(1) = vec2(0.0);
varying flat float use_accent;
varying flat float use_third;

float delta(vec3 a, vec3 b) {
    vec3 d = abs(a-b);
    return max(d.x, max(d.y, d.z));
}

void vertex() {
    use_accent = min(delta(COLOR.rgb, dye_a), delta(COLOR.rgb, dye_b)) < 0.008 ? 1.0 : 0.0;
    use_third = has_third && min(delta(COLOR.rgb, dye_c), delta(COLOR.rgb, dye_d)) < 0.008 ? 1.0 : 0.0;
}

void fragment() {
    vec4 surface = mix(main_surface, accent_surface, use_accent);
    vec4 reaction_a = mix(main_reaction, accent_reaction, use_accent);
    vec2 params = mix(repeats_corrosion.xy, repeats_corrosion.zw, use_accent);
    surface = mix(surface, third_surface, use_third);
    reaction_a = mix(reaction_a, third_reaction, use_third);
    params = mix(params, third_repeats_corrosion, use_third);
    float corrosion_affinity = params.y;
    vec3 base = COLOR.rgb;
    float rough = surface.x;
    float metallic = surface.y;
    // Explicit gradients remain valid across a non-uniform branch.
    vec2 dx = dFdx(UV) * params.x;
    vec2 dy = dFdy(UV) * params.x;
    vec2 uv = UV * params.x;
    vec4 detail;
    if (use_third > 0.5) {
        detail = textureGrad(third_map, uv, dx, dy);
    } else if (use_accent > 0.5) {
        detail = textureGrad(accent_map, uv, dx, dy);
    } else {
        detail = textureGrad(main_map, uv, dx, dy);
    }
    if (params.x < 0.5) { detail = vec4(0.5); }
    base = clamp(base * (1.0 + (detail.a - 0.5) * 2.0 * surface.w), vec3(0.0), vec3(1.0));
    rough += (detail.b - 0.5) * 0.18;
    vec2 normal_xy = detail.rg * 2.0 - 1.0;
    NORMAL_MAP = vec3(detail.rg, 0.5 + 0.5 * sqrt(max(0.0, 1.0 - dot(normal_xy, normal_xy))));
    NORMAL_MAP_DEPTH = surface.z * (1.0 - 0.65 * veyr_weather.y);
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

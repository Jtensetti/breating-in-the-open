shader_type spatial;

// Diagnostic opaque patch. Incorporate the uniforms in the production shader
// without replacing its atlas, normal map, transparency or colour attributes.
uniform vec4 dry_tint : source_color = vec4(0.65, 0.35, 0.15, 1.0);
uniform float absorbency : hint_range(0.0, 1.0) = 1.0;
uniform vec4 veyr_surface = vec4(0.0);   // wet, burning, chilled, frozen
uniform vec2 veyr_condition = vec2(0.0); // stunned, brittle

void fragment() {
	float wet = veyr_surface.x * absorbency;
	vec3 cloth = dry_tint.rgb * (1.0 - 0.35 * wet);
	vec3 frost = vec3(0.65, 0.85, 0.98);
	ALBEDO = mix(cloth, frost, max(0.2 * veyr_surface.z, 0.72 * veyr_surface.w));
	ROUGHNESS = clamp(0.8 - 0.45 * wet + 0.2 * veyr_condition.y, 0.0, 1.0);
	EMISSION = vec3(0.35, 0.08, 0.0) * veyr_surface.y;
	EMISSION += vec3(0.07, 0.09, 0.13) * veyr_condition.x;
}

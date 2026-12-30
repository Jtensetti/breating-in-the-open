shader_type spatial;
render_mode unshaded, fog_disabled;

// One clay material, fixed raking light. Keep the same value scale at all
// depths and times of day. A slight aerial fade separates successive ridges.
void fragment() {
    vec3 n = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
    float key = max(dot(n, normalize(vec3(-0.74, 0.62, 0.25))), 0.0);
    // Reflected light from the floor keeps the underside of a span visible.
    float clay = 0.09 + 0.105*max(n.y, 0.0) + 0.46*key;
    clay += 0.045*max(-n.y, 0.0);
    // Only dry ground carries trail wear in UV2. Leave vertex alpha for lava.
    float trail = smoothstep(0.08, 0.95, UV2.x - UV2.y);
    clay = mix(clay, 0.82, 0.40 * trail);
    float air = smoothstep(100.0, 1520.0, length(VERTEX));
    ALBEDO = vec3(mix(clay, 0.71, air * 0.92));
}

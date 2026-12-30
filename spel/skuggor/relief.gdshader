shader_type spatial;
render_mode unshaded, fog_disabled;

// One clay material, fixed raking light. Keep the same value scale at all
// depths and times of day. A slight aerial fade separates successive ridges.
void fragment() {
    vec3 n = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
    float key = max(dot(n, normalize(vec3(-0.74, 0.62, 0.25))), 0.0);
    float clay = 0.09 + 0.105*n.y + 0.46*key;
    float air = smoothstep(100.0, 1520.0, length(VERTEX));
    ALBEDO = vec3(mix(clay, 0.71, air * 0.92));
}

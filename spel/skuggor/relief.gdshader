shader_type spatial;
render_mode unshaded, fog_disabled;

uniform bool survey_colours = false;

// Keep the light fixed at every depth and time of day.
void fragment() {
    vec3 n = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
    float key = max(dot(n, normalize(vec3(-0.74, 0.62, 0.25))), 0.0);
    if (survey_colours) {
        // Rake light across small changes of grade without moving the surface.
        // The factors balance on level ground. Cool shade keeps the snow
        // distinct from pale stone on the back of the pass.
        vec3 relief = normalize(n * vec3(1.65, 1.0, 1.65));
        float light = max(dot(relief, normalize(vec3(-0.74, 0.62, 0.25))), 0.0);
        vec3 rgb = COLOR.rgb * mix(vec3(0.57, 0.64, 0.73), vec3(1.26, 1.21, 1.15), light);
        // Fade the last streamed tiles into the neutral horizon.
        float distance_fade = smoothstep(165.0, 970.0, length(VERTEX));
        rgb = mix(rgb, vec3(0.83, 0.86, 0.88), distance_fade * 0.95);
        if (!OUTPUT_IS_SRGB) {
            rgb = mix(rgb / 12.92, pow((rgb + 0.055) / 1.055, vec3(2.4)),
                      step(vec3(0.04045), rgb));
        }
        ALBEDO = rgb;
    } else {
        // Reflected light from the floor keeps the underside of a span visible.
        float clay = 0.09 + 0.105*max(n.y, 0.0) + 0.46*key;
        clay += 0.045*max(-n.y, 0.0);
        // Only dry ground carries trail wear in UV2. Leave vertex alpha for lava.
        float trail = smoothstep(0.08, 0.95, UV2.x - UV2.y);
        clay = mix(clay, 0.82, 0.40 * trail);
        float air = smoothstep(100.0, 1520.0, length(VERTEX));
        ALBEDO = vec3(mix(clay, 0.71, air * 0.92));
    }
}

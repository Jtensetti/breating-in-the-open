shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;
global uniform vec2 vind;
global uniform float rorelse;
varying vec3 bank;
varying vec3 world;

void vertex() {
    // Measured depth, position across the channel, distance downstream.
    bank = COLOR.rgb;
    world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
    float x = bank.g * 2.0 - 1.0;
    float t = bank.b * 2.0 - 1.0;
    // Slower bands on the broad pools, accelerating through the neck.
    float travel = (t + t * t * t * 0.42) * 28.0 - TIME * 2.05;
    float chop = sin(dot(world.xz, vind) * 2.6 - TIME * 3.1) * rorelse;
    travel += chop * 0.19;
    float ripple = sin(travel * 1.73 - x * x * 5.2 + sin(9.0 * x + t * 12.0));
    float sweep = sin(travel - x * x * 3.2 + ripple * 0.76);
    float near_view = 1.0 - smoothstep(25.0, 98.0, distance(CAMERA_POSITION_WORLD, world));
    float wet = smoothstep(0.0, 0.64, bank.r);
    float foam = (1.0 - smoothstep(0.02, 0.15, bank.r)) * (0.57 + 0.15 * ripple);
    vec3 n = normalize(vec3(0.11 * ripple + chop * 0.05, 1.0, 0.09 + 0.13 * sweep));
    NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
    float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
    vec3 water = mix(vec3(0.25, 0.63, 0.55), vec3(0.042, 0.22, 0.28), wet);
    float glint = smoothstep(0.79, 0.995, ripple * 0.39 + sweep * 0.61);
    ALBEDO = mix(water, vec3(0.72, 0.85, 0.79), foam + 0.23 * fresnel) + glint * near_view * 0.22;
    ALPHA = clamp(0.50 + wet * 0.28 + fresnel * 0.26 + foam * 0.35, 0.0, 0.94);
    ROUGHNESS = 0.22;
    SPECULAR = 0.42;
}

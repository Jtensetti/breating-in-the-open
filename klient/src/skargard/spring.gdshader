shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;
global uniform vec2 vind;
global uniform float rorelse;
varying vec4 bank;
varying vec3 world;

void vertex() {
    // Depth, cross-stream position, downstream position, 32 * dv/dt.
    bank = COLOR;
    world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
    float x = bank.g * 2.0 - 1.0;
    float t = bank.b * 2.0 - 1.0;
    // A vertex carries the same current as a wading foot. The two
    // shoulders keep their ripples but have no downstream drift. Fade
    // the last strip to zero even where a coarse triangle crosses a pool.
    float rate = bank.a * (1.0 - smoothstep(0.73, 0.77, abs(t))) / 16.0;
    // Two short, overlapping passes prevent adjacent speeds from pulling
    // the pattern apart during long sessions. Each resets at zero weight.
    vec2 age = fract(TIME * rorelse / 8.0 + vec2(0.0, 0.5)) - 0.5;
    float blend = smoothstep(0.0, 0.5, abs(age.x));
    vec2 from = t - age * (8.0 * rate);
    vec2 travel = (from + from * from * from * 0.42) * 28.0;
    float chop = sin(dot(world.xz, vind) * 2.6) * rorelse;
    travel += chop * 0.19;
    vec2 ripples = sin(travel * 1.73 - x * x * 5.2 + sin(9.0 * x + from * 12.0));
    vec2 sweeps = sin(travel - x * x * 3.2 + ripples * 0.76);
    float ripple = mix(ripples.x, ripples.y, blend);
    float sweep = mix(sweeps.x, sweeps.y, blend);
    float near_view = 1.0 - smoothstep(25.0, 98.0, distance(CAMERA_POSITION_WORLD, world));
    float wet = smoothstep(0.0, 0.64, bank.r);
    // Short, broken flecks travel with the flow. A second band curls
    // around the shallow rim, where the stones show through.
    float crosswave = sin(x * 29.0 + world.z * 2.2 + ripple + 0.8 * chop);
    vec2 eddies = sin(travel * 3.3 + crosswave * 1.8 + x * 10.0);
    float eddy = mix(eddies.x, eddies.y, blend);
    float bank_froth = 1.0 - smoothstep(0.0, 0.13, bank.r);
    float flake = smoothstep(0.68, 0.98, 0.46 * ripple + 0.27 * eddy + 0.27 * crosswave);
    float foam = bank_froth * (0.37 + 0.19 * eddy) + near_view * flake * 0.73;
    vec3 n = normalize(vec3(0.11 * ripple + chop * 0.05, 1.0, 0.09 + 0.13 * sweep));
    NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
    float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
    vec3 water = mix(vec3(0.13, 0.48, 0.37), vec3(0.018, 0.145, 0.21), wet);
    water *= 0.92 + 0.08 * smoothstep(-0.2, 0.4, crosswave + sweep);
    float glint = smoothstep(0.79, 0.995, ripple * 0.39 + sweep * 0.61);
    ALBEDO = mix(water, vec3(0.72, 0.85, 0.79), min(0.92, foam + 0.18 * fresnel)) + glint * near_view * (0.12 + 0.1 * eddy);
    ALPHA = clamp(0.50 + wet * 0.28 + fresnel * 0.26 + foam * 0.35, 0.0, 0.94);
    ROUGHNESS = mix(0.25, 0.53, foam);
    SPECULAR = 0.42;
}

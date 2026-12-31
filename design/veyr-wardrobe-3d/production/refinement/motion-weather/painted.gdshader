shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Keep the painted chart and vertex pigment. No displacement of the rig.
uniform sampler2D pigment : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D surface_orm : filter_linear_mipmap, repeat_enable;
uniform sampler2D surface_normal : hint_normal, filter_linear_mipmap, repeat_enable;
// Dry roughness, metallic, cutout threshold, V108 normal strength (0 elsewhere).
uniform vec4 dry;
uniform vec4 response;
uniform float rust;
instance uniform vec4 paint_weather : instance_index(2) = vec4(0.0);
instance uniform vec2 paint_wear : instance_index(3) = vec2(0.0);
varying float fur;

void vertex() {
    fur = UV2.y;
}

void fragment() {
    vec4 paint = texture(pigment, UV) * COLOR;
    if (paint.a < dry.z) {
        discard;
    }
    vec3 base = paint.rgb;
    float rough = dry.x;
    float metal = dry.y;
    float mask = 1.0;
    NORMAL_MAP = vec3(0.5, 0.5, 1.0);
    NORMAL_MAP_DEPTH = 0.0;
    if (dry.w > 0.0) {
        // Cold Store painter's original ORM, tangent normal and second UV set.
        vec3 orm = texture(surface_orm, UV).rgb;
        rough *= orm.g;
        metal *= orm.b;
        NORMAL_MAP = texture(surface_normal, UV).rgb;
        NORMAL_MAP_DEPTH = dry.w;
        mask = clamp(fur, 0.0, 1.0);
    }
    vec4 state = clamp(paint_weather, vec4(0.0), vec4(1.0)) * mask;
    vec2 wear = clamp(paint_wear, vec2(0.0), vec2(1.0)) * mask;
    float film = state.x * response.y;
    float frost = state.y * response.z;
    float oxide = wear.y * rust;
    base *= 1.0 - 0.36 * state.x * response.x - 0.10 * film;
    base = mix(base, vec3(0.13, 0.092, 0.059), wear.x * 0.42);
    base = mix(base, vec3(0.38, 0.12, 0.045), oxide * 0.75);
    base = mix(base, vec3(0.026, 0.018, 0.013), state.w * response.w * 0.85);
    float cover = clamp(max(frost * 0.65, state.z * 0.85), 0.0, 1.0);
    ALBEDO = mix(base, vec3(0.68, 0.79, 0.87), cover);
    ROUGHNESS = mix(mix(rough, 0.24, film * 0.8), 0.83, max(cover, oxide));
    METALLIC = mix(metal, 0.0, max(cover, oxide));
}

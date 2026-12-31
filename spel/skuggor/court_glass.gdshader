shader_type spatial;
render_mode cull_disabled, depth_draw_never, specular_schlick_ggx;

// Keep the transparent curtain in a separate surface from the opaque frame.
// Looking down into the street and looking up at the sky give different tints.
varying vec3 tint;
void vertex() {
    tint = CUSTOM1.rgb;
}
void fragment() {
    vec3 n = FRONT_FACING ? NORMAL : -NORMAL;
    float edge = pow(1.0 - clamp(abs(dot(n,VIEW)),0.0,1.0),3.0);
    vec3 ray = mat3(INV_VIEW_MATRIX) * reflect(-VIEW,n);
    float sky = smoothstep(-0.15,0.65,ray.y);
    vec3 light = mix(vec3(0.09,0.14,0.18),vec3(0.64,0.86,0.98),sky);
    ALBEDO = mix(tint,light,0.14 + 0.42*edge);
    ROUGHNESS = 0.12;
    SPECULAR = 0.86;
    METALLIC = 0.25;
    ALPHA = FRONT_FACING ? 0.43 + 0.34*edge : 0.22 + 0.23*edge;
}

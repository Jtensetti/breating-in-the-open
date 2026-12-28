shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform, fog_disabled;
#include "partikel.gdshaderinc"
void fragment() { ALBEDO = pow(c.rgb, vec3(2.2)); ALPHA = clamp(formen() * c.a, 0.0, 1.0); }

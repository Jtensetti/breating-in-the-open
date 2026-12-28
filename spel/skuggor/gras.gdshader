shader_type spatial;
render_mode cull_disabled, skip_vertex_transform;
#include "ljus.gdshaderinc"
global uniform vec2 vind; global uniform vec3 spelare; global uniform float rorelse;
varying float hojd; varying float blomma;
void vertex() {
	hojd = UV.y;
	vec3 rot = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float avst = length(rot - CAMERA_POSITION_WORLD);
	// Sjunker ner mjukt långt bort i stället för att försvinna
	v.y -= smoothstep(65.0, 110.0, avst) * 1.1;
	float vag = sin(TIME * 1.7 - dot(rot.xz, normalize(vind + vec2(0.001))) * 0.32) * 0.5 + 0.6 + sin(TIME * 4.3 + rot.x * 1.3 + rot.z) * 0.16;
	v.xz += vind * vag * 0.13 * hojd * hojd * rorelse;
	vec3 d = v - spelare; float n = 1.0 - smoothstep(0.2, 1.1, length(d.xz)); n *= 1.0 - smoothstep(0.5, 2.0, abs(d.y));
	v.xz += normalize(d.xz + vec2(0.001)) * n * 0.5 * hojd; v.y -= n * 0.35 * hojd;
	VERTEX = (VIEW_MATRIX * vec4(v, 1.0)).xyz;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	blomma = COLOR.a;
}
void fragment() {
	vec3 f = lin(mix(vec3(dot(COLOR.rgb, vec3(0.3, 0.59, 0.11))), COLOR.rgb, 0.86)) * mix(0.8, 1.22, hojd);
	if (blomma > 0.1 && hojd > 0.72) { f = lin(blomma < 0.4 ? vec3(1.0, 0.86, 0.35) : blomma < 0.6 ? vec3(1.0, 0.97, 0.94) : vec3(0.86, 0.52, 0.86)); }
	ALBEDO = f; ROUGHNESS = 1.0; SPECULAR = 0.0;
}
void light() { DIFFUSE_LIGHT += (0.72 * ATTENUATION) * LIGHT_COLOR / PI; }

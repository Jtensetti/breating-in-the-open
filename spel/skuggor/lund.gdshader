shader_type spatial;
render_mode cull_disabled, skip_vertex_transform;
stencil_mode write, 1;   // leaves ask the outline to pass them by
global uniform vec2 vind;
global uniform float rorelse;
#include "ljus.gdshaderinc"
varying vec2 plats;
varying vec3 ton;
varying float blad;

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	ton = COLOR.rgb;
	blad = step(0.,UV.y);
	if (blad > 0.5) {
		vec3 rot = MODEL_MATRIX[3].xyz;
		float fas = TIME * 1.8 - dot(rot.xz - nollpunkt, normalize(vind + vec2(0.001))) * 0.96;
		float puls = sin(fas) * 0.57 + sin(fas * 1.3 + rot.y * 2.8) * 0.19 + 0.59;
		float fladder = sin(fas * 3.2 + p.x + 7. * p.z);
		vec2 drag = vind * rorelse * UV.y;
		p.xz += drag * (0.099 * puls + 0.028 * fladder);
		p.y += length(drag) * 0.055 * fladder;
	}
	plats = p.xz - nollpunkt;
	VERTEX = (VIEW_MATRIX * vec4(p,1.)).xyz;
	NORMAL = normalize(mat3(MODELVIEW_MATRIX) * NORMAL);
}

float pensel(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f*f*(3.-2.*f);
	vec4 v = dot(i,vec2(17.,139.)) + vec4(0.,17.,139.,156.);
	vec4 n = fract(sin(v) * 1739.73);
	return mix(mix(n.x,n.y,f.x),mix(n.z,n.w,f.x),f.y);
}

void fragment() {
	if (blad > 0.5) {
		// The thin ribs disappear at a distance, but the bright edge remains.
		float u = (UV.x-0.5) / max(0.05,UV.y);
		float nerv = 0.049 * sin(84.*u) * (1.-smoothstep(0.012,0.07,fwidth(u)));
		ALBEDO = ton * (0.90 + nerv + 0.069 * smoothstep(0.81,1.,UV.y));
	} else {
		vec2 uv = UV * vec2(9.,2.8);
		uv.x += 1.37 * pensel(uv*0.49);
		float bark = pensel(uv) * 0.65 + pensel(uv*3.71) * 0.35;
		ALBEDO = ton * (0.57 + 0.94*bark);
	}
	ALBEDO = ute(ALBEDO, plats);
	ROUGHNESS = 0.93;
	SPECULAR = 0.;
}

void light() {
	float d = dot(NORMAL,LIGHT);
	vec3 sken = malat(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,VIEW_MATRIX);
	if (blad > 0.5) {
		// Sunlight passes through a leaf and comes out deeper and warmer.
		// Lamps only reach as far as their own range.
		float toward = pow(clamp(dot(-VIEW,LIGHT),0.,1.),4.);
		vec3 through = vec3(1.0,0.74,0.42) * (max(-d,0.) * 0.80 + toward * 0.55);
		sken = (vec3(0.30 + 0.60*max(d,0.)) + through) * ATTENUATION * LIGHT_COLOR / PI;
		if (LIGHT_IS_DIRECTIONAL) {
			sken += (1.-ATTENUATION) * (mix(markstuds,himmelsken,dot(NORMAL,VIEW_MATRIX[1].xyz)*0.5+0.5) * 1.1 + vec3(0.17,0.10,0.035) * LIGHT_COLOR / PI);
		}
	}
	DIFFUSE_LIGHT += sken;
}

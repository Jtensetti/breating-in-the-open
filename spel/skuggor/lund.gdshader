shader_type spatial;
render_mode cull_disabled, skip_vertex_transform;
global uniform vec2 vind;
global uniform float rorelse;
varying vec3 ton;
varying float blad;

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	ton = COLOR.rgb;
	blad = step(0.,UV.y);
	if (blad > 0.5) {
		vec3 rot = MODEL_MATRIX[3].xyz;
		float fas = TIME * 1.8 - dot(rot.xz, normalize(vind + vec2(0.001))) * 0.96;
		float puls = sin(fas) * 0.57 + sin(fas * 1.3 + rot.y * 2.8) * 0.19 + 0.59;
		float fladder = sin(fas * 3.2 + p.x + 7. * p.z);
		vec2 drag = vind * rorelse * UV.y;
		p.xz += drag * (0.099 * puls + 0.028 * fladder);
		p.y += length(drag) * 0.055 * fladder;
	}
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
		// De tunna ribborna försvinner på avstånd, men den ljusa randen består.
		float u = (UV.x-0.5) / max(0.05,UV.y);
		float nerv = 0.049 * sin(84.*u) * (1.-smoothstep(0.012,0.07,fwidth(u)));
		ALBEDO = ton * (0.90 + nerv + 0.069 * smoothstep(0.81,1.,UV.y));
	} else {
		vec2 uv = UV * vec2(9.,2.8);
		uv.x += 1.37 * pensel(uv*0.49);
		float bark = pensel(uv) * 0.65 + pensel(uv*3.71) * 0.35;
		ALBEDO = ton * (0.57 + 0.94*bark);
	}
	ROUGHNESS = 0.93;
	SPECULAR = 0.;
}

void light() {
	float d = dot(NORMAL,LIGHT);
	vec3 sken = vec3(smoothstep(-0.3,0.86,d)) * ATTENUATION;
	if (blad > 0.5) {
		// Solljus genom löven. Punktljus bidrar bara inom sin räckvidd.
		sken = vec3(0.39 + 0.54*abs(d)) * ATTENUATION;
		if (LIGHT_IS_DIRECTIONAL) {
			sken += vec3(0.19,0.13,0.055) * (1.-ATTENUATION);
		}
	}
	DIFFUSE_LIGHT += sken * LIGHT_COLOR / PI;
}

shader_type spatial;
// L-02. A single warning from the world's pressure wave, independent of local frame time.
uniform float varsel = 0.0;
global uniform float rorelse;
varying vec2 yta;

float ring(float x) {
	return exp(-x*x);
}
float vag(float r) {
	float t = abs(varsel);
	float kraft = smoothstep(0.0, 0.10, t) * (1.0 - smoothstep(0.89, 1.0, t));
	// With calmer motion the ring stops at the inner or the outer edge.
	float radie = mix(0.31, 0.71, step(0.0, varsel));
	if (rorelse > 0.5) radie = mix(0.06, 0.97, varsel > 0.0 ? t : 1.0 - t);
	float d = (r - radie) * sign(varsel);
	return kraft * (ring(d*17.0) - 0.5*ring((d+0.078)*16.0) + 0.32*ring((d+0.16)*15.0));
}
void vertex() {
	yta = VERTEX.xz / 0.31;
	VERTEX.y += 0.009 * vag(length(yta)) * rorelse;
}
void fragment() {
	float r = length(yta);
	float w = vag(r);
	float lutning = vag(r+0.04) - vag(r-0.04);
	vec2 rikt = yta / max(0.001, r);
	NORMAL_MAP = vec3(vec2(0.5) - 0.16*lutning*rikt, 1.0);
	vec3 djup = mix(vec3(0.016,0.12,0.13), vec3(0.055,0.42,0.43), 0.7*r + 0.3);
	float glans = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0), 3.0);
	vec3 c = mix(djup, vec3(0.51,0.82,0.86), 0.42*glans);
	c *= 1.0-0.47*smoothstep(0.86,1.0,r);
	c += vec3(0.58,0.74,0.69)*max(w,0.0);
	ALBEDO = c;
	EMISSION = c*0.16;
	ROUGHNESS = 0.22;
	SPECULAR = 0.58;
}

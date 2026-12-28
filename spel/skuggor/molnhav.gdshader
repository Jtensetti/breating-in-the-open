shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, fog_disabled;

uniform vec3 kant : source_color;
uniform vec3 sol : source_color;
uniform float dag;
uniform vec2 drift;
varying vec3 p;

float brus(vec2 q) {
	vec2 i=floor(q), a=fract(q);
	a=a*a*(3.-2.*a);
	vec4 s=dot(i,vec2(1.,157.))+vec4(0.,1.,157.,158.);
	vec4 n=fract(sin(s)*43758.5453);
	return mix(mix(n.x,n.y,a.x),mix(n.z,n.w,a.x),a.y);
}

// Mellan skären. Världskoordinater gör att öppningarna ligger kvar
// när man cirklar över dem. Fallande höjd öppnar sikten mot landningen.
void vertex() {
	p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec2 q = p.xz*0.009 + drift;
	float grov = brus(q);
	float d = distance(p.xz,CAMERA_POSITION_WORLD.xz);
	float nara = 1.-smoothstep(220.,770.,d);
	float detalj = 0.53*brus(q*3.3) + 0.27*brus(q*7.7) + 0.13*brus(q*16.5) + 0.07*brus(q*30.4);
	float fylld = 0.56*grov + 0.44*detalj;
	float ljust = smoothstep(0.28,0.7,fylld + 0.36*(grov-brus(q+vec2(0.19,0.1))));
	vec3 skugga = mix(kant*0.58,vec3(0.55,0.73,0.91),dag);
	vec3 ljus = mix(kant*0.87, mix(vec3(1.,0.99,0.98),sol,0.25),dag);
	ALBEDO = mix(kant*vec3(0.86,0.9,0.96),mix(skugga,ljus,ljust),0.38 + 0.62*nara);
	float tacke = smoothstep(0.26,0.47,fylld);
	ALPHA = mix(1.,tacke,nara)*smoothstep(208.,294.,CAMERA_POSITION_WORLD.y)*(1.-smoothstep(1450.,2210.,d));
}

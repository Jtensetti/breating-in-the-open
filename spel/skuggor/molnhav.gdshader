shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, fog_disabled;

uniform vec3 kant : source_color;
uniform vec3 sol : source_color;
uniform float dag;
uniform vec2 drift;
uniform float gryn = 0.0;
global uniform vec2 nollpunkt;
global uniform sampler2D penslar : filter_linear_mipmap, repeat_enable;
varying vec3 p;

// Between the skerries. World coordinates keep the openings in place
// when you circle above them. Falling height opens the view towards the landing.
void vertex() {
	p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
}
float heap(vec2 q) {
	return 0.66*texture(penslar,q).g + 0.24*texture(penslar,q*3.1+0.37).g + 0.10*texture(penslar,q*8.3).g;
}
void fragment() {
	vec2 q = (p.xz - nollpunkt)*0.00095 + drift*0.23;
	float d = distance(p.xz,CAMERA_POSITION_WORLD.xz);
	float nara = 1.-smoothstep(260.,900.,d);
	float fylld = heap(q);
	// Compare with the cloud toward the sun to find lit shoulders and folds.
	float slope = fylld - heap(q+vec2(0.021,0.012));
	float brush = texture(penslar,q*vec2(4.6,7.0)).r - 0.5;
	float lit = smoothstep(-0.16,0.13,slope + (fylld-0.5)*0.34 + brush*0.07);
	vec3 skugga = mix(kant*0.50,mix(vec3(0.40,0.52,0.78),vec3(0.55,0.42,0.62),gryn),dag);
	vec3 mitt = mix(kant*0.68,mix(vec3(0.70,0.80,0.93),vec3(0.95,0.64,0.58),gryn),dag);
	vec3 ljus = mix(kant*0.95,mix(vec3(0.97,0.975,0.97),vec3(1.0,0.86,0.62),gryn),dag);
	vec3 c = mix(mix(skugga,mitt,smoothstep(0.0,0.5,lit)),ljus,smoothstep(0.5,0.95,lit));
	ALBEDO = mix(mix(kant,mitt,0.55),c,0.30 + 0.70*nara);
	float tacke = smoothstep(0.34,0.52,fylld + brush*0.05);
	ALPHA = mix(1.,tacke,nara)*smoothstep(208.,294.,CAMERA_POSITION_WORLD.y)*(1.-smoothstep(1450.,2210.,d));
}

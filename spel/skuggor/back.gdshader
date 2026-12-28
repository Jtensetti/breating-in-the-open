shader_type spatial;
render_mode cull_disabled;
uniform bool fall = false;
global uniform float rorelse;
global uniform vec3 spelare;
global uniform vec2 vind;
varying vec3 p;

float hash(vec2 uv) {
	vec3 v = fract(uv.xyx * vec3(0.1031,0.103,0.097));
	v += dot(v,v.yzx + 33.33);
	return fract((v.x+v.y)*v.z);
}
float noise(vec2 q) {
	vec2 i = floor(q), f = fract(q);
	f = f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}

// Vattenytan ligger kvar på 330,12 m i båda fallen. Vid kanten vrids
// nätet runt Z. Lokalt -Y pekar då åt höger i världen.
void vertex() {
	p = (MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	float t = TIME*rorelse;
	float x = abs(p.x-120.0);
	if (fall) {
		float drop = max(0.0,330.12-p.y);
		float flight = sqrt(2.0*drop/23.0);
		float drift = flight*flight*0.06;
		VERTEX.y -= sign(p.x-120.0)*flight*(1.15+0.09*sin(13.0*p.z+t)) + vind.x*drift;
		VERTEX.z += vind.y*drift;
	} else {
		float wave = sin(3.1*x+4.8*p.z-t*3.1)+0.4*sin(6.6*x-3.1*p.z-t*3.5);
		VERTEX.y += wave*0.008*rorelse*(1.0-smoothstep(33.1,33.8,x));
	}
}

// De fyra hällarna använder samma axlar, delning och radie som i gard.rs.
float ford(vec2 q) {
	float i = clamp(floor((q.y-305.8)/0.8+0.5),0.0,3.0);
	vec2 center = vec2(117.0+0.21*mod(i,2.0),305.8+0.8*i);
	return length(q-center)-0.50;
}

void fragment() {
	float t = TIME*rorelse;
	float z = p.z-307.0;
	if (fall) {
		// Samma falltid som vid utkastet. Stråken blir längre ju fortare vattnet går.
		float flight = sqrt(2.0*max(0.0,330.12-p.y)/23.0);
		vec2 q = vec2(flight-t,z+0.035*sin(8.0*flight-t));
		float streak = 0.62*noise(q*vec2(4.0,7.0))+0.38*noise(q*vec2(11.0,23.0));
		float spray = smoothstep(0.38,0.77,streak+0.13*flight);
		ALBEDO = mix(vec3(0.035,0.39,0.46),vec3(0.83,0.98,1.0),spray);
		EMISSION = ALBEDO*0.15;
		ALPHA = (0.32+0.61*spray)*smoothstep(286.0,318.0,p.y+streak*6.0)
			*(1.0-smoothstep(1.13,1.50,abs(z)-0.15*streak));
	} else {
		float x = abs(p.x-120.0);
		float near_detail = 1.0-smoothstep(13.0,39.0,distance(p,CAMERA_POSITION_WORLD));
		vec2 q = vec2(x-t*0.78,z);
		float a = noise(q*vec2(1.38,3.35));
		float b = noise(q*vec2(3.6,8.0)+vec2(t*0.72,a));
		float n = 0.6*a+0.4*b;

		// Tunna ljuslinjer där de tre vågsystemen möts. Mjuka upp nätet på avstånd.
		vec2 uv = p.xz*vec2(12.0,16.0)+vec2(a,b)*2.65;
		float lattice = sin(uv.x+t)+cos(uv.y-t*0.73)+sin((uv.x+uv.y)*0.81-t*0.84);
		float caustic = (1.0-smoothstep(0.0,0.32,abs(lattice)))*near_detail;

		// Vatten runt hällarna och fötterna. Uppe på bron eller vadet är man torr.
		float edge = 1.5-abs(z);
		float rock = ford(p.xz);
		float wet = (1.0-step(330.13,spelare.y))*step(329.9,spelare.y)*step(abs(spelare.z-307.0),1.5);
		float radius = length(p.xz-spelare.xz);
		float wake = wet*(1.0-smoothstep(0.22,0.93,radius))*sin(radius*25.0-t*6.5);
		float shore = 1.0-smoothstep(0.0,0.47,min(edge,rock));
		float curl = abs(min(rock,edge)-0.13*n+0.025*sin(t*3.0+z*13.0));
		float foam = (1.0-smoothstep(0.01,0.08,curl))*smoothstep(0.22,0.58,b);
		foam += smoothstep(0.58,0.79,b)*smoothstep(32.4,33.8,x);
		foam += smoothstep(0.45,0.95,wake)*0.62;

		vec2 slope = vec2(a-0.5,b-0.5)*vec2(0.32,0.5);
		slope += (p.xz-spelare.xz)*wake*0.25;
		vec3 normal = normalize(vec3(slope.x,1.0,slope.y));
		NORMAL = normalize((VIEW_MATRIX*vec4(normal,0.0)).xyz);
		float fresnel = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),3.0);
		float glint = smoothstep(0.79,0.90,b+0.1*a)*near_detail;
		vec3 c = mix(vec3(0.02,0.235,0.32),vec3(0.13,0.66,0.64),smoothstep(0.17,0.82,n));
		c = mix(c,vec3(0.43,0.76,0.88),0.52*fresnel);
		c *= 1.0-0.24*shore;
		c += caustic*vec3(0.21,0.28,0.17)*(0.4+0.6*a);
		float white = clamp(foam+glint,0.0,1.0);
		ALBEDO = mix(c,vec3(0.88,0.99,1.0),white);
		EMISSION = ALBEDO*0.09+vec3(0.16)*white;
		ALPHA = min(0.96,0.48+0.20*fresnel+0.44*white+0.14*caustic)
			*smoothstep(0.0,0.075,edge);
	}
	ROUGHNESS = 0.25;
	SPECULAR = 0.51;
}

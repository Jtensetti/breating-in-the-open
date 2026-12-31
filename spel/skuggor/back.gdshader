shader_type spatial;
render_mode cull_disabled;
uniform bool fall = false;
uniform bool plunge = false;
global uniform float rorelse;
global uniform vec3 spelare;
global uniform vec2 vind;
global uniform vec4 molnskugga;
global uniform sampler2D penslar : filter_linear_mipmap, repeat_enable;
varying vec3 p;
varying float distance_to_lip;
varying float stream_phase;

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

// The split and the 0.78 to 1.15 m/s run match back::brook_current.
// Integrate travel time along the last metres instead of stretching
// the moving texture as TIME increases. Heights use the same 23 m/s²
// gravity as the traveller.
void vertex() {
	p = (MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	float t = TIME*rorelse;
	float x = abs(p.x-120.0);
	float dz = p.z-300.0;
	float lip = sqrt(max(0.0,34.0*34.0-dz*dz));
	distance_to_lip = lip-x;
	float gradient = 0.37/(lip-27.0);
	stream_phase = min(x,27.0)+0.78*log(1.0+gradient*max(x-27.0,0.0)/0.78)/gradient;
	if (fall) {
		float drop = max(0.0,330.12-p.y);
		float flight = sqrt(2.0*drop/23.0);
		float drift = flight*flight*0.06;
		VERTEX.y -= sign(p.x-120.0)*flight*(1.15+0.09*sin(13.0*p.z+t)) + vind.x*drift;
		VERTEX.z += vind.y*drift;
	} else if (plunge) {
		VERTEX.xz += vind*0.06*(2.0*(330.12-p.y)/23.0);
	} else {
		float wave = sin(3.1*stream_phase+4.8*p.z-t*3.1)+0.4*sin(6.6*stream_phase-3.1*p.z-t*3.5);
		float eye = length(p.xz-vec2(120.0,307.0));
		float spring = 1.0-smoothstep(0.0,0.57,eye);
		VERTEX.y += wave*0.008*rorelse*smoothstep(0.0,0.7,distance_to_lip);
		VERTEX.y += spring*(0.067+0.021*sin(eye*21.0-t*5.0)*rorelse);
	}
}

// The ford uses the collision discs from gard.rs.
float ford(vec2 q) {
	float i = clamp(floor((q.y-305.8)/0.8+0.5),0.0,3.0);
	vec2 center = vec2(117.0+0.21*mod(i,2.0),305.8+0.8*i);
	return length(q-center)-0.50;
}

void fragment() {
	float t = TIME*rorelse;
	float z = p.z-307.0;
	if (fall) {
		// The same flight time stretches streaks as the falling water speeds up.
		float flight = sqrt(2.0*max(0.0,330.12-p.y)/23.0);
		vec2 q = vec2(flight-t,z+0.035*sin(8.0*flight-t));
		float streak = 0.62*noise(q*vec2(4.0,7.0))+0.38*noise(q*vec2(11.0,23.0));
		float spray = smoothstep(0.38,0.77,streak+0.18*min(1.0,flight));
		ALBEDO = mix(vec3(0.035,0.39,0.46),vec3(0.83,0.98,1.0),spray);
		EMISSION = ALBEDO*0.15;
		ALPHA = (0.32+0.61*spray)
			*(1.0-smoothstep(1.13,1.50,abs(z)-0.15*streak));
	} else if (plunge) {
		vec2 local = (UV-0.5)*9.0;
		float grain = noise(local*4.8+vec2(t,-t));
		float d = length(local*vec2(1.1,0.83))+0.32*(grain-0.5);
		float ring = sin(d*12.0-t*5.1+grain);
		float burst = 1.0-smoothstep(0.5,1.9,d);
		float ripple = smoothstep(0.62,1.0,ring)*(1.0-smoothstep(1.5,3.45,d));
		ALBEDO = mix(vec3(0.34,0.82,0.86),vec3(0.92,1.0,1.0),grain);
		EMISSION = ALBEDO*0.17;
		ALPHA = max(burst,ripple*0.55)*(0.42+0.58*grain);
	} else {
		float x = abs(p.x-120.0);
		float near_detail = 1.0-smoothstep(13.0,39.0,distance(p,CAMERA_POSITION_WORLD));
		vec2 q = vec2(stream_phase-t*0.78,z);
		float a = noise(q*vec2(1.38,3.35));
		float b = noise(q*vec2(3.6,8.0)+vec2(t*0.72,a));
		float n = 0.6*a+0.4*b;

		// Fine caustics soften with distance.
		vec2 uv = p.xz*vec2(12.0,16.0)+vec2(a,b)*2.65;
		float lattice = sin(uv.x+t)+cos(uv.y-t*0.73)+sin((uv.x+uv.y)*0.81-t*0.84);
		float caustic = (1.0-smoothstep(0.0,0.32,abs(lattice)))*near_detail;

		// Only submerged feet disturb the stream.
		float edge = 1.5-abs(z);
		float rock = ford(p.xz);
		float wet = (1.0-step(330.13,spelare.y))*step(329.9,spelare.y)*step(abs(spelare.z-307.0),1.5);
		float radius = length(p.xz-spelare.xz);
		float wake = wet*(1.0-smoothstep(0.22,0.93,radius))*sin(radius*25.0-t*6.5);
		float shore = 1.0-smoothstep(0.0,0.47,min(edge,rock));
		float curl = abs(min(rock,edge)-0.13*n+0.025*sin(t*3.0+z*13.0));
		float foam = (1.0-smoothstep(0.01,0.08,curl))*smoothstep(0.22,0.58,b);
		foam += smoothstep(0.58,0.79,b)*(1.0-smoothstep(0.0,1.4,distance_to_lip));
		// Irregular rings radiate from a clear upwelling at the fork.
		float eye = length(vec2(x,z));
		float ring = sin(eye*21.0-t*5.0+0.68*a);
		float vent = 1.0-smoothstep(0.08,0.52,eye);
		foam += vent*smoothstep(0.28,0.73,b);
		foam += (1.0-smoothstep(0.24,1.05,eye))*smoothstep(0.73,1.0,ring)*0.46;
		foam += smoothstep(0.45,0.95,wake)*0.62;

		vec2 slope = vec2(a-0.5,b-0.5)*vec2(0.32,0.5);
		slope += (p.xz-spelare.xz)*wake*0.25;
		slope += (p.xz-vec2(120.0,307.0))*vent*(0.81-0.32*ring);
		vec3 normal = normalize(vec3(slope.x,1.0,slope.y));
		NORMAL = normalize((VIEW_MATRIX*vec4(normal,0.0)).xyz);
		float fresnel = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),3.0);
		// Thin painted strokes ride the same current as the foam.
		float stroke = texture(penslar,q*vec2(0.21,0.46)).r;
		float strand = texture(penslar,q*vec2(0.42,0.30)+0.31).b;
		float glint = smoothstep(0.74,0.86,stroke)*smoothstep(0.42,0.66,strand)*near_detail*0.8;
		foam *= mix(0.35,1.0,smoothstep(0.34,0.60,strand));
		vec3 c = mix(vec3(0.018,0.20,0.27),vec3(0.10,0.60,0.54),smoothstep(0.20,0.80,0.55*n+0.45*stroke));
		// Pale bed under the shallows.
		c = mix(c,vec3(0.34,0.66,0.46),shore*0.34);
		c = mix(c,vec3(0.43,0.76,0.88),0.52*fresnel);
		c *= 1.0-0.24*shore;
		c = mix(c,vec3(0.035,0.75,0.72),vent*0.7);
		c += caustic*vec3(0.21,0.28,0.17)*(0.4+0.6*a);
		float white = clamp(foam+glint,0.0,1.0);
		ALBEDO = mix(c,vec3(0.80,0.95,0.94),white*0.88);
		EMISSION = (ALBEDO*0.09+vec3(0.10)*white)*(1.0-0.85*molnskugga.w);
		ALPHA = min(0.96,0.48+0.20*fresnel+0.44*white+0.14*caustic)
			*smoothstep(0.0,0.075,edge);
	}
	ROUGHNESS = 0.25;
	SPECULAR = 0.51;
}

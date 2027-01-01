shader_type spatial;
render_mode cull_disabled;
global uniform vec2 vind;
global uniform float rorelse;
uniform vec3 bom;
varying vec3 ton;

void vertex() {
	ton = COLOR.rgb;
	if (UV.x >= 0.0) {
		float u = UV.x;
		float t = TIME*rorelse;
		float fart = clamp(length(vind),0.0,1.0);
		vec3 upp = vec3(0.,1.,0.);
		vec3 luft = vec3(vind.x,0.,vind.y);
		// When the wind turns the train sinks below the boom. The crossbar
		// keeps its side through the turn, in perfectly still air too.
		vec3 radial = normalize(MODEL_MATRIX[3].xyz*vec3(1.,0.,1.));
		float riktning = dot(luft,radial) < 0.0 ? -1.0 : 1.0;
		vec3 lang = normalize(mix(radial,luft*riktning,smoothstep(0.0,0.55,fart)));
		vec3 sida = cross(upp,lang);
		float fas = 1.64*t-u*0.68;
		float svaj = sin(fas)*0.085*rorelse;
		vec3 drag = luft + sida*svaj*fart+upp*(1.7*fart*fart-0.47);
		vec3 knut = bom+u*normalize(drag);
		float lut = rorelse*fart*(0.38*sin(fas)+0.13*cos(t*2.7-u));
		vec3 tvar = sida*cos(lut)+upp*sin(lut);
		vec3 rygg = upp*cos(lut)-sida*sin(lut);
		vec3 p = knut+tvar*VERTEX.x+rygg*VERTEX.y+lang*VERTEX.z;
		float band = abs(UV.y);
		float fladder = sin(5.2*t-10.0*band+u+sign(UV.y))*fart*rorelse;
		p += band*(1.15*luft-upp*(0.84-0.55*fart));
		p += sida*(UV.y*0.16+band*(0.18*fladder+0.12*sin(fas)*rorelse*fart));
		p += upp*(0.12*band*fladder);
		VERTEX = p;
		NORMAL = normalize(lang+0.28*upp);
	}
}

void fragment() {
	ALBEDO = ton;
	ROUGHNESS = 0.91;
	SPECULAR = 0.0;
}

void light() {
	// Thin cloth lets sunlight through from both sides.
	DIFFUSE_LIGHT += (0.54+0.45*abs(dot(NORMAL,LIGHT)))*LIGHT_COLOR*ATTENUATION/PI;
}

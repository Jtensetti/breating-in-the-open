shader_type sky;

uniform vec3 topp : source_color = vec3(0.22, 0.5, 0.84);
uniform vec3 kant : source_color = vec3(0.8, 0.91, 0.94);
uniform vec3 solf : source_color = vec3(1.0, 0.93, 0.75);
uniform vec3 soldir = vec3(0.4, 0.6, 0.3);
uniform float natt = 0.0; uniform float moln = 0.5; uniform float under = 0.0; uniform float t = 0.0;
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0.0, k = 0.5; for (int i = 0; i < 4; i++) { a += brus(p) * k; p = p * 2.07 + 3.1; k *= 0.5; } return a; }
uniform float hojd;
// Höga sönderskurna fjäll bortom spelområdets horisont.
// Profilen använder hela riktningen så att norr och söder ser olika ut.
float fjall(vec2 v) {
	vec2 p = v*3.4 + vec2(0.7,1.3);
	float toppar = max(0.,1.0-abs(v.x+0.006)*6.8) * smoothstep(0.2,0.6,-v.y);
	float h = 0.003 + toppar * 0.127;
	float vikt = 0.075;
	for (int i=0;i<6;i++) {
		h += (0.66 - abs(brus(p)*2.-1.))*vikt;
		p = p*2.15 + vec2(13.71,2.1);
		vikt *= 0.54;
	}
	return h;
}

// Betrakta molnen från sidan. En mjuk union av rundade bullar bryts
// upp av virvlar vid konturen. På avstånd smälter små moln in i diset.
vec3 molnbank(vec3 bak, vec2 v, float y, float bas, float skala, float fas, vec3 varm, vec3 kall) {
	float rad = atan(v.x,-v.y)/TAU;
	float x = rad*skala+fas;
	float h = (y-bas)*skala/TAU;
	float av = 8.;
	vec2 uv = vec2(x,h);
	float detalj = fbm(uv * 4.7);
	float spret = (detalj - 0.53)*0.25;
	for (int i=-1;i<=1;i++) {
		float id = mod(floor(x)+float(i),skala);
		float stor = h2(vec2(id, skala));
		float r = 0.30 + 0.55 * stor;
		vec2 centrum = vec2(floor(x)+float(i)+0.4+0.24*h2(vec2(id,8.)),0.13*stor);
		vec2 q = (uv-centrum)*vec2(0.82,1.);
		float kurva = length(q) - r;
		kurva = min(kurva, length(q-vec2(0.54,0.05)*r)-0.69*r);
		kurva = min(kurva, length(q+vec2(0.81,-0.18)*r)-0.5*r);
		av = min(av,kurva);
	}
	av += spret;
	float ljus = smoothstep(-0.15,0.84,h) * 0.49 + detalj*0.49 + smoothstep(-0.21,0.0,av)*0.39;
	float mjuk = smoothstep(-0.52,0.19,h)*(1.-smoothstep(-0.02,0.027,av));
	return mix(bak,mix(kall,varm,clamp(ljus,0.,1.)),mjuk);
}

vec3 fjarr(vec3 bak,vec3 d) {
	vec2 v = normalize(d.xz+vec2(0.0001,0.0));
	float y = d.y + (hojd-330.) * 0.00032;
	float dag = 1.-natt;
	vec3 vit = mix(kant*0.71, mix(vec3(1.,0.99,0.97), solf, 0.24),dag);
	vec3 bla = mix(kant*0.53, mix(vec3(0.45,0.64,0.86),kant,0.15),dag);
	if (y < 0.29) {
		bak = mix(bak,kant,(1.-smoothstep(-0.018,0.155,y))*0.85);
		vec2 uv = vec2(atan(v.x,-v.y),y);
		if(y>0.004) {
			bak = molnbank(bak,v,y,0.067,44.,t*0.008+11.,vit,bla);
		}
		float h = fjall(v);
		if (y < h+0.003) {
			vec2 bank = vec2(uv.x*33.,y*21.);
			float pensel = fbm(bank*vec2(2.4,1.15)+y*vec2(51.,0.));
			float sol = smoothstep(0.41,0.59,pensel+0.10*sin(bank.x*4.+bank.y*6.));
			float sno = smoothstep(0.007,0.023,y*0.57+pensel*0.045-(h-y)*0.51-0.037);
			vec3 berg = mix(bla*vec3(0.62,0.76,0.97),bla*1.03,sol);
			berg = mix(berg,mix(bla*1.11,vit,0.25+0.75*sol),sno);
			berg = mix(kant,berg,0.40+0.6*smoothstep(-0.02,0.108,y));
			bak = mix(bak,berg,smoothstep(-0.002,0.0015,h-y));
		}
		if(y<0.09) {
			bak = molnbank(bak,v,y,-0.041,59.,t*0.019+29.,vit,bla*0.94);
			bak = molnbank(bak,v,y,-0.136,43.,t*0.027+88.,vit,bla*0.97);
			bak = mix(mix(kant,bla,0.4),bak,smoothstep(-0.205,-0.071,y));
		}
	}
	return bak;
}

void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0);
	float hog = smoothstep(140.0,290.0,hojd) * (1.-under);
	vec3 azur = mix(kant, vec3(0.14,0.70,0.93),hog*0.89*(1.-natt));
	vec3 f = mix(azur, topp, pow(y, 0.65));
	if (d.y < 0.0) { f = mix(kant, kant * 0.75, clamp(-d.y * 3.0, 0.0, 1.0)); }
	float s = max(dot(d, normalize(soldir)), 0.0);
	f += solf * (pow(s, 6.0) * 0.16 + pow(s, 90.0) * 0.35) * (1.0 - natt);
	f = mix(f, vec3(1.0, 0.97, 0.88) * 1.6, smoothstep(0.99925, 0.9996, s) * (1.0 - natt));
	float m = max(dot(d, normalize(-soldir * vec3(1.0, 1.0, 0.6))), 0.0); f = mix(f, vec3(0.88, 0.93, 1.0), smoothstep(0.9993, 0.9995, m) * natt);
	if (natt > 0.01 && d.y > 0.0) { vec3 q = floor(d * 170.0); float st = h2(q.xy + q.z * 17.0); f += vec3(0.8, 0.9, 1.0) * step(0.9965, st) * natt * (0.4 + 0.6 * fract(st * 991.0)) * smoothstep(0.0, 0.25, d.y); }
	if (d.y > 0.01) {
		vec2 p = d.xz / (d.y + 0.16) * 1.35 + vec2(t * 0.006, t * 0.002);
		float c = fbm(p * 1.5); float c2 = fbm(p * 1.5 + normalize(soldir).xz * 0.14);
		float a = smoothstep(0.78 - moln * 0.36, 0.92 - moln * 0.26, c) * smoothstep(0.01, 0.16, d.y);
		vec3 vit = mix(mix(kant, vec3(1.0), 0.7) * mix(vec3(1.0), solf, 0.35), topp * 0.5 + kant * 0.42, clamp((c2 - c) * 4.0 + 0.35, 0.0, 1.0));
		f = mix(f, vit * mix(1.0, 0.22, natt), a * 0.92);
	}
	if (hog > 0. && d.y < 0.39) { f=mix(f,fjarr(f,d),hog); }
	f = mix(f, mix(vec3(0.012, 0.02, 0.045), vec3(0.05, 0.14, 0.17), pow(max(1.0 - abs(d.y), 0.0), 3.0)), under);
	COLOR = f;
}

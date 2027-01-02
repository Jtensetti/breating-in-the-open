shader_type sky;

uniform vec3 topp : source_color = vec3(0.22, 0.5, 0.84);
uniform vec3 kant : source_color = vec3(0.8, 0.91, 0.94);
uniform vec3 solf : source_color = vec3(1.0, 0.93, 0.75);
uniform vec3 soldir = vec3(0.4, 0.6, 0.3);
uniform float natt = 0.0; uniform float moln = 0.5; uniform float under = 0.0; uniform float t = 0.0;
uniform float gryn = 0.0;
uniform float hojd;
uniform float skur = 0.0;              // how hard it rains here
// Painted by tools/paint/make_textures.gd. RG faces, B rises, A covers.
uniform sampler2D clouds : filter_linear, repeat_enable;
uniform sampler2D paint : filter_linear, repeat_enable;

float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
vec3 pigment(vec3 c) { return pow(c, vec3(2.2)); }

// High, jagged mountains beyond the horizon of the playing area.
// The profile uses the whole direction so that north and south look different.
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

// One ring of painted cloud around the traveller. `turns` whole copies of the
// strip fit the horizon, `base` is where the flat bottoms rest and `row`
// picks heaped banks (0) or loose clouds (1).
vec3 ring(vec3 back, vec3 d, float y, float turns, float base, float phase, float row, float haze, float strength) {
	float az = atan(d.x, -d.z);
	float texel = TAU / turns / 2048.0;
	float up = (y - base) / texel;
	float high = row > 0.5 ? 500.0 : 455.0;
	if (up < -42.0 || up > high) { return back; }
	vec2 uv = vec2(az / TAU * turns + phase, ((row > 0.5 ? 1016.0 : 470.0) - up) / 1024.0);
	vec4 c = textureLod(clouds, uv, 0.0);
	if (c.a < 0.004) { return back; }
	vec3 n = vec3(c.rg * 2.0 - 1.0, 0.0);
	n.z = sqrt(max(0.0, 1.0 - dot(n, n)));
	// The moon takes over the same modelling at night.
	vec3 sun = normalize(natt > 0.5 ? -soldir * vec3(1.0, 1.0, 0.6) : soldir);
	vec3 side = vec3(cos(az), 0.0, sin(az));
	float face = dot(n, vec3(dot(sun, side), sun.y, dot(sun, -d)));
	float brush = textureLod(paint, uv * vec2(7.0, 3.5), 0.0).b - 0.5;
	float lit = smoothstep(-0.30, 0.62, face + (c.b - 0.42) * 0.62 + brush * 0.30);
	float crest = smoothstep(0.52, 0.80, face * 0.6 + c.b * 0.5 + brush * 0.2);
	vec3 shade = mix(mix(pigment(vec3(0.71, 0.77, 0.88)), kant, 0.24), pigment(vec3(0.80, 0.68, 0.82)), gryn * 0.85);
	vec3 body = mix(mix(pigment(vec3(0.94, 0.95, 0.985)), kant, 0.2), pigment(vec3(1.0, 0.83, 0.76)), gryn * 0.85);
	vec3 light = mix(pigment(vec3(1.0, 0.995, 0.965)), pigment(vec3(1.0, 0.95, 0.80)), gryn * 0.9);
	shade = mix(shade, pigment(vec3(0.20, 0.25, 0.42)), natt);
	body = mix(body, pigment(vec3(0.29, 0.36, 0.55)), natt);
	light = mix(light, pigment(vec3(0.52, 0.60, 0.78)), natt);
	// Rain clouds are lit from nowhere in particular.
	vec3 slate = mix(pigment(vec3(0.66, 0.70, 0.76)) * mix(1.0, 0.12, natt), back, 0.45);
	shade = mix(shade, slate * 0.84, skur); body = mix(body, slate, skur); light = mix(light, slate * 1.18, skur);
	vec3 colour = mix(mix(shade, body, smoothstep(0.0, 0.62, lit)), light, max(crest, smoothstep(0.62, 1.0, lit)));
	// Thin rims catch the sun when it stands behind them.
	float toward = max(dot(d, normalize(soldir)), 0.0);
	colour += (1.0 - skur) * solf * pow(toward, 9.0) * (1.0 - smoothstep(0.35, 1.0, c.a * (0.45 + 0.55 * n.z))) * 0.5 * (1.0 - natt);
	// Air gathers around the foot of every bank.
	float mist = clamp(haze + (1.0 - smoothstep(0.0, 0.55, c.b)) * 0.55, 0.0, 1.0);
	colour = mix(colour, back, mist * 0.75);
	return mix(back, colour, c.a * strength);
}

vec3 skyline(vec3 bak, vec3 d) {
	vec2 v = normalize(d.xz+vec2(0.0001,0.0));
	float y = d.y + (hojd-330.) * 0.00032;
	float dag = 1.-natt;
	vec3 vit = mix(kant*0.71, mix(vec3(1.,0.99,0.97), solf, 0.24 + 0.5 * gryn),dag);
	vec3 bla = mix(kant*0.53, mix(mix(vec3(0.45,0.64,0.86),kant,0.15), pigment(vec3(0.66,0.60,0.80)), gryn * 0.8),dag);
	if (y < 0.34) {
		bak = mix(bak,kant,(1.-smoothstep(-0.018,0.155,y))*0.75*(1.0 - 0.5*gryn));
		bak = ring(bak, d, y, 5.0, 0.055, t*0.00012+0.31, 0.0, 0.30, 0.95);
		float h = fjall(v);
		if (y < h+0.003) {
			vec2 bank = vec2(atan(v.x,-v.y)*33.,y*21.);
			float pensel = textureLod(paint, bank*vec2(0.11,0.20)+y*vec2(2.1,0.), 0.0).r;
			float grov = textureLod(paint, bank*vec2(0.043,0.05), 0.0).r;
			pensel = 0.5 + (pensel - 0.5) * 0.28 + (grov - 0.5) * 0.24;
			float sol = smoothstep(0.44,0.56,pensel+0.06*sin(bank.x*4.+bank.y*6.));
			float sno = smoothstep(0.007,0.023,y*0.57+pensel*0.045-(h-y)*0.51-0.037);
			vec3 berg = mix(bla*vec3(0.62,0.76,0.97),bla*1.03,sol);
			berg = mix(berg,mix(bla*1.11,vit,0.25+0.75*sol),sno);
			berg = mix(kant,berg,0.40+0.6*smoothstep(-0.02,0.108,y));
			bak = mix(bak,berg,smoothstep(-0.002,0.0015,h-y));
		}
		bak = ring(bak, d, y, 4.0, -0.035, t*0.0002+0.77, 0.0, 0.16, 1.0);
		bak = ring(bak, d, y, 3.0, -0.150, t*0.0003+0.12, 0.0, 0.0, 1.0);
		if (y < -0.06) { bak = mix(mix(kant,bla,0.4),bak,smoothstep(-0.205,-0.071,y)); }
	}
	return bak;
}

// Hill behind hill, each paler than the last, for a traveller on the ground.
// Soft sums of waves, so no crest is a straight line and none repeats in view.
vec3 downs(vec3 back, vec3 d) {
	if (d.y > 0.17 || d.y < -0.03) { return back; }
	float a = atan(d.x, -d.z);
	vec3 near = mix(mix(pigment(vec3(0.33, 0.48, 0.66)), pigment(vec3(0.52, 0.42, 0.60)), gryn * 0.8), pigment(vec3(0.08, 0.11, 0.21)), natt);
	near = mix(near, kant * 0.5, skur * 0.6);
	for (int i = 0; i < 3; i++) {
		float k = float(i);
		float far = 1.0 - k * 0.5;
		// Whole numbers of waves close the circle at due south.
		float h = 0.5 + 0.30 * sin(a * (3.0 + k) + k * 2.1 + 0.6) + 0.20 * sin(a * (7.0 + 2.0 * k) + k * 4.0) + 0.09 * sin(a * (17.0 + 4.0 * k) + k);
		float peak = max(0.0, sin(a * (5.0 + k) + 1.7 * k)) * (brus(vec2(a * 9.0 + k * 31.0, 3.0)) + 0.5 * brus(vec2(a * 23.0 + k * 11.0, 7.0)));
		h = mix(0.012, 0.030, h) * (1.0 + 0.5 * far) + peak * 0.045 * far * far;
		float y = d.y - (h - 0.006 * k);
		float cover = 1.0 - smoothstep(-0.0008, 0.0008, y);
		float brush = textureLod(paint, vec2(a * 2.3, d.y * 9.0 + k * 0.3), 0.0).g - 0.5;
		vec3 tone = near * (1.0 + 0.35 * brush) * (1.0 + 0.5 * smoothstep(-0.02, 0.0, y));
		// Mist lies in every valley between them.
		float mist = mix(0.42, 0.80, far) + 0.30 * (1.0 - smoothstep(-0.030, 0.0, y));
		back = mix(back, mix(tone, kant * 0.96, clamp(mist, 0.0, 0.94)), cover);
	}
	return back;
}

void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0);
	float hog = smoothstep(140.0,290.0,hojd) * (1.-under);
	vec3 sun = normalize(soldir);
	vec3 azur = mix(kant, vec3(0.14,0.70,0.93),hog*0.72*(1.-natt)*(1.0-gryn));
	vec3 f = mix(azur, topp, pow(y, 0.62));
	if (d.y < 0.0) { f = mix(kant, kant * 0.75, clamp(-d.y * 3.0, 0.0, 1.0)); }
	float s = max(dot(d, sun), 0.0);
	// Low sun: gold beside it, rose further round and lavender opposite.
	float open = gryn * (1.0 - under);
	if (open > 0.001) {
		float round_sun = dot(normalize(d.xz + vec2(0.0001, 0.0)), normalize(sun.xz)) * 0.5 + 0.5;
		vec3 far = mix(pigment(vec3(0.76, 0.75, 0.95)), pigment(vec3(1.0, 0.78, 0.74)), smoothstep(0.10, 0.72, round_sun));
		f = mix(f, mix(topp, pigment(vec3(0.62, 0.69, 0.93)), 0.92), open * 0.85);
		f = mix(f, far, open * exp(-y * 1.9) * 0.95);
		f = mix(f, pigment(vec3(1.0, 0.89, 0.64)), open * exp(-y * 3.4) * pow(round_sun, 4.0));
	}
	f += solf * (pow(s, 6.0) * 0.14 + pow(s, 48.0) * 0.13 + pow(s, 420.0) * 0.38) * (1.0 - natt) * (1.0 - under);
	if (AT_CUBEMAP_PASS) {
		COLOR = mix(f, vec3(0.03, 0.08, 0.11), under);
	} else {
		f = mix(f, vec3(1.0, 0.95, 0.80) * 2.2, smoothstep(0.99925, 0.9996, s) * (1.0 - natt));
		if (natt > 0.01) {
			vec3 lunar = normalize(-soldir * vec3(1.0, 1.0, 0.6));
			float m = max(dot(d, lunar), 0.0);
			f += pigment(vec3(0.44, 0.55, 0.80)) * (pow(m, 14.0) * 0.16 + pow(m, 190.0) * 0.5) * natt;
			if (d.y > 0.0) {
				vec4 band = texture(paint, d.xz / (d.y + 0.45) * 0.22 + 0.3);
				float river = exp(-pow(dot(d, normalize(vec3(0.62, 0.34, -0.71))) * 3.6, 2.0));
				f += mix(vec3(0.030, 0.045, 0.105), vec3(0.09, 0.06, 0.11), band.r) * river * band.g * natt * 0.9 * smoothstep(0.02, 0.35, d.y);
				vec3 q = d * 125.0;
				vec3 cell = floor(q);
				float st = h2(cell.xy + cell.z * 17.0);
				float gate = 0.968 - river * 0.03;
				if (st > gate) {
					float r = length(fract(q) - 0.5);
					float size = 0.10 + 0.24 * fract(st * 991.0);
					float twinkle = 0.75 + 0.25 * sin(t * (1.0 + fract(st * 313.0) * 2.0) + st * 900.0);
					vec3 hue = mix(vec3(0.72, 0.84, 1.0), vec3(1.0, 0.88, 0.70), step(0.72, fract(st * 577.0)));
					f += hue * (1.0 - smoothstep(size * 0.3, size, r)) * natt * twinkle * (0.5 + size * 2.4) * smoothstep(0.0, 0.25, d.y);
				}
			}
			float disc = smoothstep(0.99900, 0.99915, m);
			float seas = texture(paint, (d - lunar).xz * 5.0 + 0.2).g;
			f = mix(f, mix(vec3(0.62, 0.70, 0.86), vec3(1.0, 0.98, 0.92), smoothstep(0.35, 0.62, seas)) * 1.25, disc * natt);
		}
		if (d.y > 0.02 && under < 0.5) {
			// High, thin strokes drawn out along the wind.
			vec2 p = d.xz / (d.y + 0.22) + vec2(t * 0.0011, t * 0.0004);
			vec2 along = vec2(dot(p, vec2(0.86, 0.51)), dot(p, vec2(-0.51, 0.86)));
			float veil = texture(paint, along * vec2(0.055, 0.085)).g;
			float hair = texture(paint, along * vec2(0.10, 0.26) + veil * 0.10).r;
			float a = smoothstep(0.66 - moln * 0.12, 1.02 - moln * 0.12, veil + (hair - 0.5) * 0.30) * smoothstep(0.04, 0.30, d.y);
			vec3 wisp = mix(mix(vec3(0.95, 0.97, 1.0), solf, 0.2), pigment(vec3(1.0, 0.74, 0.66)), gryn * 0.8);
			f = mix(f, mix(wisp, pigment(vec3(0.15, 0.19, 0.32)), natt), a * 0.55);
			// Loose fair-weather heaps drift nearer, below the strokes.
			f = ring(f, d, d.y, 3.0, 0.13, t * 0.00045 + 0.41, 1.0, 0.10, smoothstep(0.30, 0.62, moln));
			if (moln > 0.5) { f = ring(f, d, d.y, 2.0, 0.30, t * 0.0007 + 0.05, 1.0, 0.0, smoothstep(0.52, 0.74, moln)); }
		}
		if (hog < 1.0 && under < 0.5) {
			float ground = 1.0 - hog;
			f = ring(f, d, d.y, 3.0, -0.030, t * 0.00022 + 0.18, 0.0, 0.20, ground);
			f = mix(f, downs(f, d), ground);
		}
		if (hog > 0. && d.y < 0.42) { f=mix(f,skyline(f,d),hog); }
		f = mix(f, mix(vec3(0.012, 0.02, 0.045), vec3(0.05, 0.14, 0.17), pow(max(1.0 - abs(d.y), 0.0), 3.0)), under);
		COLOR = f;
	}
}

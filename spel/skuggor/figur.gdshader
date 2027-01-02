shader_type spatial;
render_mode cull_back;
#include "res://skuggor/ljus.gdshaderinc"
// All animation is computed here, so that hundreds of figures can move at once.
// CUSTOM0 stores joint coordinates and knee height, or a plant wind profile.
// CUSTOM1 is colour. UV stores bone and surface type.
global uniform vec2 vind; global uniform float rorelse;
global uniform vec3 spelare;
// Snow or ash lying on trees and roofs, set by skript/atmosphere.gd. Colour and strength.
global uniform vec4 nedfall;
// Untouched model coordinates keep the weave still against the moving body.
varying vec3 pensel;
varying vec2 plats;
varying float materialtyp;
varying float bar;                  // 1 placed model, 2 plant, 0 town mesh or living figure
varying float ute_i_det;            // 1 for somebody under open sky
varying vec3 shelter;                // daylight that reaches this spot, set in fragment
varying float gloss;                 // how smooth this spot is, for the light
varying vec3 farg; varying float glod; varying float blixt; varying float is_;
mat2 r2(float a) { float s = sin(a), c = cos(a); return mat2(vec2(c, s), vec2(-s, c)); }
void vridx(inout vec3 p, inout vec3 n, vec3 o, float a) { mat2 m = r2(-a); p.yz = m * (p.yz - o.yz) + o.yz; n.yz = m * n.yz; }  // positive = forward for what hangs down
void vridy(inout vec3 p, inout vec3 n, vec3 o, float a) { mat2 m = r2(-a); p.xz = m * (p.xz - o.xz) + o.xz; n.xz = m * n.xz; }
void vridz(inout vec3 p, inout vec3 n, vec3 o, float a) { mat2 m = r2(a); p.xy = m * (p.xy - o.xy) + o.xy; n.xy = m * n.xy; }
// 40–51. A lighter chain of joints for the seven species in M-01.
// Hooves and knees share a pivot even when the material changes.
// Pose 11 is the grounded Brindlehorn or Bellowram, its saddle and
// traveller. Both sides of the saddle must travel the same distance.
float seat_rise(float phase, float amp, float run) {
	float trot = 0.024 * (1.0 - cos(2.0 * phase));
	float spring = 0.042 - 0.055 * cos(2.0 * phase + 1.06) + 0.032 * sin(phase - 2.0);
	return mix(trot, spring, run) * min(amp, 1.0) * rorelse;
}

void hoof_stride(inout vec3 p, inout vec3 n, int leg, vec3 hip, float knee,
		float phase, float amp, float run) {
	// Contact phases match gait::contact. At a trot opposite diagonals
	// land together. The hind pair push off first at full stretch.
	float beat = leg == 41 ? 1.50 * run : (leg == 42 ? PI - 0.62 * run :
			(leg == 43 ? PI + 2.10 * run : 0.0));
	float step_phase = phase - beat;
	float stance = cos(step_phase);
	float fold = max(-stance, 0.0) * 0.88 * amp;
	float angle = -sin(step_phase) * 0.51 * amp + fold * 0.46;
	float weight = clamp(1.0 - p.y / hip.y, 0.0, 1.0);
	if (knee > -90.0) {
		// The rig supplies knee depth in the spare component of the X hinge.
		vridx(p,n,vec3(0.0,knee,hip.x),-fold);
	}
	vridx(p,n,hip,angle);
	// Let the planted foot reach the floor for the load-bearing arc.
	p.y -= weight * hip.y * (1.0 - cos(angle)) * smoothstep(0.48,0.90,stance);
}

// The five raid leaders. One row per attack, three to a leader, in the order of
// karna::data. Arms are right swing, right spread, left swing, left spread.
// The body is lean, twist, lift and the raised right leg.
const vec4 GATHER_ARMS[15] = {
	vec4(2.9, 0.15, 2.9, 0.15), vec4(1.5, 1.2, 0.9, 0.2), vec4(0.0),
	vec4(2.4, 0.9, 0.3, 0.8), vec4(0.2, 1.9, 0.2, 1.9), vec4(0.0),
	vec4(-0.9, 0.5, -0.9, 0.5), vec4(0.6, 1.2, 0.6, 1.2), vec4(0.0),
	vec4(0.8, 0.3, 2.9, 0.2), vec4(1.4, -0.7, 1.4, 1.3), vec4(0.0),
	vec4(1.9, 0.7, 1.9, 0.7), vec4(2.6, 0.8, 0.4, 0.3), vec4(0.1, 0.1, 0.5, 0.6) };
const vec4 GATHER_BODY[15] = {
	vec4(-0.35, 0.0, 0.0, 0.0), vec4(-0.1, -0.8, 0.0, 0.0), vec4(0.0),
	vec4(-0.15, -0.5, 0.0, 0.0), vec4(-0.1, 0.0, 0.7, 0.0), vec4(0.0),
	vec4(-0.45, 0.0, 0.0, 0.0), vec4(-0.1, 0.2, 0.0, 1.2), vec4(0.0),
	vec4(-0.2, 0.7, 0.0, 0.0), vec4(0.0, 0.9, 0.0, 0.0), vec4(0.0),
	vec4(-0.3, 0.0, 0.0, 0.9), vec4(-0.2, -0.6, 0.0, 0.0), vec4(0.7, -0.2, 0.0, 0.0) };
const vec4 STRIKE_ARMS[15] = {
	vec4(0.55, -0.15, 0.55, -0.15), vec4(1.3, -0.5, 0.6, 0.5), vec4(0.0),
	vec4(1.55, 0.0, -0.5, 0.5), vec4(1.5, -0.4, 1.5, -0.4), vec4(0.0),
	vec4(1.5, 0.25, 1.5, 0.25), vec4(0.1, 0.6, 0.1, 0.6), vec4(0.0),
	vec4(-0.4, 0.4, 0.9, -0.1), vec4(1.3, 1.2, 1.3, -0.6), vec4(0.0),
	vec4(0.4, 0.2, 0.4, 0.2), vec4(0.5, -0.6, 0.2, 0.6), vec4(2.2, 0.0, 0.3, 0.5) };
const vec4 STRIKE_BODY[15] = {
	vec4(0.8, 0.0, 0.0, 0.0), vec4(0.25, 1.0, 0.0, 0.0), vec4(0.0),
	vec4(0.2, 0.5, 0.0, 0.0), vec4(0.4, 0.0, 0.0, 0.0), vec4(0.0),
	vec4(0.5, 0.0, 0.0, 0.0), vec4(0.3, 0.0, 0.0, 0.0), vec4(0.0),
	vec4(0.35, -0.5, 0.0, 0.0), vec4(0.1, -1.1, 0.0, 0.0), vec4(0.0),
	vec4(0.55, 0.0, 0.0, 0.0), vec4(0.5, 0.8, 0.0, 0.0), vec4(-0.25, 0.2, 0.0, 0.0) };

void fauna(inout vec3 p, inout vec3 n, int ben, vec3 led, float kna,
		float fas, float amp, float pose, float t, float varsel) {
	float fart = min(amp, 1.3);
	float andas = sin(1.7 * t) * rorelse;
	// 12 flutters, 14 soars, 13 swims. All three tuck the legs.
	bool fladder = pose == 12.0, glid = pose == 14.0;
	bool flyg = (pose > 1.5 && pose < 2.5) || fladder || glid;
	bool hoof = pose == 11.0;
	if (ben == 40 && kna > 0.0) {
		// Swimmers and worms bend along the body. `kna` is their length.
		float along = 0.5 - p.z / kna;
		float wave = sin(t * mix(5.2, 1.5, smoothstep(0.5, 6.0, kna)) - along * 5.0 + fas);
		float reach = (0.03 + 0.10 * along * along) * kna * rorelse;
		p.x += wave * reach;
		n.z += wave * 0.25 * n.x;
		n = normalize(n);
		return;
	}
	float run = hoof ? smoothstep(1.0,1.45,amp) : 0.0;
	if (hoof && ben >= 41 && ben <= 44) {
		hoof_stride(p,n,ben,led,kna,fas,amp,run);
	} else if (ben >= 41 && ben <= 44) {
		float steg = fas + ((ben == 41 || ben == 44) ? 0.0 : PI);
		float lyft = max(0.0, sin(steg + 2.25));
		if (kna > -90.0) {
			vridx(p,n,vec3(led.x,kna,led.z),flyg ? -0.75 : -lyft*0.68*fart);
		}
		vridx(p,n,led,flyg ? -0.92 : sin(steg)*0.46*fart);
	} else if (ben == 45) {
		float vila = max(0.0,1.0-fart);
		float beta = hoof ? 0.0 : pow(max(0.0,sin(t*0.61)),3.0)*vila*rorelse;
		vridy(p,n,led,0.11*sin(t*0.9)*vila*rorelse);
		vridx(p,n,led,-0.047*andas - 0.048*fart*sin(fas*2.0)*rorelse - 0.49*beta + 0.21*varsel);
	} else if (ben == 46) {
		vridy(p,n,led,0.12*andas+0.12*sin(fas)*fart);
	} else if (ben == 47 || ben == 48) {
		float sida = ben == 47 ? 1.0 : -1.0;
		if (fladder) {
			// Fast wings beat in bursts and glide between them.
			float burst = smoothstep(-0.5, 0.1, sin(t * 1.3));
			vridz(p,n,led,sida*(0.22 + (0.10 + 0.78*burst)*sin(t*15.0)*rorelse));
		} else if (glid) {
			// The outer wing follows the root a moment later.
			float ut = length(p.xz - led.xz);
			vridz(p,n,led,sida*(0.10 + 0.24*sin(t*1.5 - ut*0.42)*rorelse));
		} else if (kna > 0.0 && !flyg) {
			// Folded along the flank. `kna` is the angle back from the shoulder.
			vridz(p,n,led,-sida*0.16 + sida*0.03*andas);
			vridy(p,n,led,sida*kna);
		} else {
			vridz(p,n,led,sida*(flyg ? 0.63+0.18*sin(t*5.2) : 0.055*andas+0.11*sin(fas)*fart));
		}
	} else if (ben == 49 || ben == 50) {
		vridy(p,n,led,(ben == 49 ? 1.0 : -1.0)*(0.07*andas+varsel*0.31));
	} else if (ben == 51) {
		p.xz = led.xz + (p.xz-led.xz)*(1.0+0.065*andas+0.18*varsel);
	}
	// Short steps if the legs are short. A warning shifts the weight forward.
	float kropp = smoothstep(0.0,0.95,p.y);
	if (hoof) {
		p.y += kropp * seat_rise(fas,amp,run);
	} else if (!flyg) {
		p.y += kropp * (0.008*andas + 0.032*abs(cos(fas))*fart - varsel*0.06);
	}
}

// The server decides what Pibble is holding. Empty paws rest against the fur.
// Neither nose nor paws move an object in the simulation.
void pibble(inout vec3 p, inout vec3 n, int ben, vec3 led,
		float fas, float amp, float pose, float t) {
	float steg = sin(fas)*amp;
	float andetag = sin(t*3.0)*rorelse;
	if (ben == 61 || ben == 62) {
		float fot = (ben == 61 ? 1.0 : -1.0)*steg;
		p.z += fot*0.035;
		p.y += max(0.0,fot)*0.03;
	} else if (ben == 63 || ben == 64) {
		float s = sign(led.x);
		if (pose > 0.5) {
			p.x += s*0.044;
			p.z += 0.008;
		} else {
			p.x += s*0.017;
			p.y -= 0.038 + 0.008*steg*s;
			p.z -= 0.048;
		}
	} else {
		if (ben == 65) {
			vridy(p,n,led,0.35*andetag);
			p.y += 0.012*andetag;
		}
		if (ben == 66) {
			float blinka = smoothstep(0.998,1.0,sin(t*1.72))*rorelse;
			p.y = 0.238+(p.y-0.238)*(1.0-0.96*blinka);
		}
		float vikt = smoothstep(0.035,0.26,p.y);
		p.y += vikt*(0.006*andetag + 0.014*abs(steg));
		p.x += vikt*0.012*steg;
	}
}

void vertex() {
	int ben = int(UV.x + 0.5); int yta = int(UV.y + 0.5);
	vec3 led = CUSTOM0.xyz; float kna = CUSTOM0.w;
	vec3 p = VERTEX, n = NORMAL;
	float fas = INSTANCE_CUSTOM.x, amp = INSTANCE_CUSTOM.y;
	int sjal = 0;
	bool ledad = ben >= 20 && ben < 40;
	if (ledad) {
		// The phase is in [0,2π). Keep the precision of the flags in GL Compatibility.
		sjal = int(fas / 8.0);
		fas -= 8.0 * float(sjal);
	}
	float pose = floor(INSTANCE_CUSTOM.z + 0.001), pr = fract(INSTANCE_CUSTOM.z + 0.001);
	int bitar = int(INSTANCE_CUSTOM.w + 0.5); int hand = bitar / 64; int fl = bitar - hand * 64;
	float fro = COLOR.a;
	bool frusen = (fl & 4) != 0; if (frusen) { amp *= 0.0; }
	float t = TIME + fro * 40.0; if (frusen) { t = fro * 40.0; }
	if (ben >= 60) {
		pibble(p,n,ben,led,fas,amp,pose,t);
	} else if (ben >= 40) {
		fauna(p,n,ben,led,kna,fas,amp,pose,t, hand == 4 ? sin(PI*pr) : 0.0);
	} else if (pose < 100.0) {
		bool in_saddle = pose == 11.0;
		if (in_saddle) { pose = 8.0; }
		int original = ben;
		if (ledad) { ben = ben >= 30 ? ben-30 : ben-20; }
		bool verktyg = original == 37 || original == 38;
		if (verktyg) { ben = 0; }
		// 27–29 are the hem of the coat, sails and bottles. They are not hooves.
		if (original >= 27 && original <= 29) { ben = 0; }
		float s1 = sin(fas), lut = 0.0, sank = 0.0, vrid = 0.0;
		bool arm = ben == 3 || ben == 4, uben = ben == 1 || ben == 2, ovre = arm || ben == 5 || ben == 6;
		float sida = (ben == 1 || ben == 3) ? -1.0 : 1.0;
		if (ledad && arm) { sida *= -1.0; }
		float a = 0.0, k = 0.0, ut = 0.0;   // hip/shoulder, knee/elbow, out to the side
		float andas = sin(t * 1.6) * rorelse;
		if (uben) { float f = fas + (ben == 2 ? PI : 0.0); a = sin(f) * 0.72 * min(amp, 1.25); k = max(0.0, sin(f + 2.3)) * 1.15 * min(amp, 1.3) + 0.05; }
		if (arm) { float f = fas + (sida < 0.0 ? PI : 0.0); a = sin(f) * 0.62 * min(amp, 1.2) + andas * 0.025; k = 0.22 + 0.6 * min(amp, 1.2); ut = 0.1; }
		if (pose < 0.5) { sank = abs(cos(fas)) * 0.05 * min(amp, 1.2) - 0.02 * amp; lut = 0.13 * smoothstep(0.7, 1.7, amp); }
		else if (pose < 1.5) { if (uben) { a = sida * 0.55 + 0.15; k = 0.7; } if (arm) { a = 0.5; ut = 1.25 + sin(t * 9.0) * 0.1; k = 0.3; } }
		else if (pose < 2.5) { lut = 0.42; if (uben) { a = -0.35 + sin(t * 2.4 + sida) * 0.1; k = 0.35; } if (arm) { a = PI - 0.42; ut = 0.0; k = 0.0; } }
		else if (pose < 3.5) { float f = fas + (sida > 0.0 ? PI : 0.0); if (uben) { a = 0.75 + sin(f + PI) * 0.45 * amp; k = 1.35; } if (arm) { a = 2.45 + sin(f) * 0.45 * amp; k = 0.35; ut = 0.12; } }
		else if (pose < 4.5) { lut = 1.12; float f = t * 5.5 + (sida > 0.0 ? PI : 0.0); if (uben) { a = sin(f) * 0.42; k = 0.25; } if (arm) { a = 1.6 + sin(f) * 1.25; ut = 0.3; } sank = -0.35; }
		else if (pose < 5.5) { vrid = 1.15; sank = -0.17; if (uben) { a = sida * 0.5; k = 0.65; } if (arm) { ut = 1.15; a = sin(t * 3.0) * 0.15; } }
		else if (pose < 6.5) { if (uben) { a = 1.75; k = 1.9; } if (arm) { a = 1.35; k = 1.2; } }
		else if (pose < 7.5) { if (uben) { a = sida * 0.14; k = 0.18; } if (arm) { ut = 0.85; a = 0.1; } }
		else if (pose < 8.5) {
			float run = in_saddle ? smoothstep(1.0,1.45,amp) : 0.0;
			if (uben) { a = 1.15; ut = 0.42; k = 1.25 + 0.18 * run; }
			if (arm) { a = 0.85 + 0.22 * run; k = 0.35; }
			sank = in_saddle ? seat_rise(fas,amp,run) : abs(s1) * 0.06 * amp * rorelse;
			lut = 0.14 * smoothstep(0.6,1.6,amp) + 0.20 * run;
		}
		else { if (uben) { a = 1.35; k = 2.1; } if (arm) { a = 0.9; k = 0.2; } lut = 0.3; }   // on its knees
		float sv = 0.0; float hv = 0.0;
		if (hand >= 1 && hand <= 3) {
			float up = smoothstep(0.0, 0.28, pr), ner = smoothstep(0.28, 0.52, pr), till = smoothstep(0.7, 1.0, pr);
			if (hand == 1) { sv = (-0.75 * up + 1.35 * ner) * (1.0 - till); if (ben == 4) { a = mix(mix(a, 2.6, up), 0.55, ner); ut = mix(0.35, -0.2, ner); k = mix(1.0, 0.05, ner); } }
			if (hand == 2) { sv = (0.9 * up - 1.65 * ner) * (1.0 - till); if (ben == 4) { a = 1.45; ut = mix(-0.7, 0.85, ner); k = mix(0.7, 0.05, ner); } }
			if (hand == 3) { hv = (-0.25 * up + 0.75 * ner) * (1.0 - till); if (arm) { a = mix(mix(a, 3.0, up), 0.75, ner); k = mix(0.9, 0.0, ner); ut = -0.12; } }
		} else if (hand == 4) { float u = smoothstep(0.0, 0.75, pr), d = smoothstep(0.88, 0.97, pr); if (arm) { a = mix(mix(a, 2.75, u), 0.5, d); k = mix(0.8, 0.1, d); } hv = -0.22 * u + 0.55 * d; if (ben >= 7 && ben <= 10) { a = 0.0; } }
		else if (hand >= 12) {
			// The blow lands at 0.8, when the server deals it. The rest is recovery.
			int row = min(hand - 12, 14);
			float u = smoothstep(0.0, 0.5, pr), d = smoothstep(0.7, 0.8, pr), back = 1.0 - smoothstep(0.84, 0.97, pr);
			vec4 swing = mix(GATHER_ARMS[row], STRIKE_ARMS[row], d), body = mix(GATHER_BODY[row], STRIKE_BODY[row], d) * u * back;
			hv = body.x; sv = body.y; sank += body.z;
			if (arm) { a = mix(a, ben == 4 ? swing.x : swing.z, u * back); ut = mix(ut, ben == 4 ? swing.y : swing.w, u * back); k = mix(k, mix(0.8, 0.1, d), u * back); }
			if (ben == 2) { a += body.w; k += body.w * 1.1; }
		}
		else if (hand == 5) { if (arm) { a = 1.35; k = 1.0; ut = -0.3; } sank -= 0.05; }
		else if (hand == 6) { if (ben == 4) { a = 1.2 + sin(t * 7.0) * 0.12; k = 1.55; ut = -0.25; } }
		// 11 = ready. 7 = filling and 8 = using. The movement starts only
		// with word from the server. The tool and the right hand share a mount.
		bool i_hand = ledad && (hand == 7 || hand == 8 || hand == 11);
		// A stowed grip rides with the body. An active tool keeps its
		// original launch alignment for the duration of the action.
		if ((hand == 9 || hand == 10 || i_hand) && ledad && !(in_saddle && hand == 11)) {
			lut = 0.0; sank = 0.0; vrid = 0.0;
		}
		if (i_hand && (ben == 4 || verktyg)) {
			float fyll = hand == 7 ? sin(pr*PI) : 0.0;
			float bruk = hand == 8 ? sin(PI*sqrt(pr)) : 0.0;
			float vila = hand == 11 ? 1.0 : smoothstep(0.52,0.98,pr);
			// The distance from grip to tip is 27 cm. The tip on
			// firing matches karna::verktyg::grepp along local +Z.
			vec3 e = vec3(-0.28,1.078,0.02);
			vec3 g = vec3(-0.319,0.87,0.16);
			vec3 e1 = vec3(-0.297,1.134,0.161);
			vec3 g1 = vec3(-0.328,1.14,0.41);
			g1.y += -0.16*fyll + 0.033*bruk - 0.064*vila;
			g1.z -= 0.052*bruk + 0.065*vila;
			e1 += vec3(-0.011*fyll,-0.052*fyll-0.048*vila,-0.038*bruk-0.046*vila);
			if (verktyg) {
				if (original == 38) { p.y = led.y+(p.y-led.y)*(1.0-0.62*bruk); }
				vridx(p,n,led,-0.26*fyll+0.15*bruk-0.13*vila);
				p += g1-led;
			} else if (original == 34) {
				float w = clamp(dot(p-e,g-e)/dot(g-e,g-e),0.0,1.0);
				p += mix(e1-e,g1-g,w);
			} else {
				float w = clamp(dot(p-led,e-led)/dot(e-led,e-led),0.0,1.0);
				p += (e1-e)*w;
			}
		} else if ((hand == 9 || hand == 10) && arm && ledad) {
			// Two hands around a stone 52 cm in front of the body. Only when
			// the server has confirmed the bearer and no other grip has taken over.
			vec3 e = vec3(sida*0.28,1.078,0.02);
			vec3 g = vec3(sida*0.319,0.87,0.16);
			vec3 e1 = vec3(sida*0.24,1.08,0.23);
			vec3 g1 = hand == 10 ? vec3(sida*0.05,1.04,0.42) : vec3(sida*0.114,1.0,0.515);
			if (original >= 30) {
				float w = clamp(dot(p-e,g-e)/dot(g-e,g-e),0.0,1.0);
				p += mix(e1-e,g1-g,w);
			} else {
				float w = clamp(dot(p-led,e-led)/dot(e-led,e-led),0.0,1.0);
				p += (e1-e)*w;
			}
		} else if (uben || arm) {
			if (ledad) {
				// Separate forearms and shins keep the whole tool in
				// the hand when it passes the height of the elbow during a blow.
				if (arm) {
					k -= 0.45;
					if (pose > 1.5 && pose < 2.5) { a = 0.08; k = -0.56; ut = 1.36; }
					if (hand == 5 && ben == 3) { a = 0.64; k = -0.54; ut = -0.52; }
				}
				if (original >= 30) {
					vridx(p,n,vec3(led.x,kna,arm ? 0.02 : led.z),uben ? -k : k);
				}
			} else if (kna > -90.0) { float w = smoothstep(kna + 0.03, kna - 0.03, VERTEX.y); vridx(p, n, vec3(0.0, kna, led.z), (uben ? -k : k) * w); }
			vridx(p, n, led, a); vridz(p, n, led, ut * sida);
		}
		if (ben >= 7 && ben <= 10) {
			float f = fas + ((ben == 7 || ben == 10) ? 0.0 : PI); float fk = pose > 1.5 && pose < 2.5 ? 0.0 : 1.0;
			if (kna > -90.0) { float w = smoothstep(kna + 0.05, kna - 0.05, VERTEX.y); vridx(p, n, vec3(led.x, kna, led.z), -max(0.0, sin(f + 2.2)) * 0.95 * min(amp, 1.2) * w * fk); }
			vridx(p, n, led, sin(f) * 0.62 * min(amp, 1.25) * fk + (pose > 1.5 && pose < 2.5 ? -0.9 : 0.0));
		}
		if (ben == 5) { vridx(p, n, led, -hv * 0.6 - lut * 0.7 + andas * 0.02 + (pose > 3.5 && pose < 4.5 ? -0.3 : 0.0)); vridy(p, n, led, sin(t * 0.45) * 0.16 * rorelse * (1.0 - min(amp, 1.0)) - sv * 0.6); }
		if (original == 26) {
			// The wind is given in the world plane. For the scarf, go back to
			// the player's coordinates before shifting the loose end.
			vec3 bris = vec3(vind.x,0.0,vind.y) * mat3(MODEL_MATRIX);
			float del = smoothstep(0.04,0.52,length(p-led));
			p.xz += del * (0.13*bris.xz - vec2(0.0,amp*0.22)) * rorelse;
			p.y += del * (0.08*sin(t*4.2-del*3.0)+0.05*amp)*rorelse;
		} else if (original == 27) {
			float fall = smoothstep(0.0,0.7,0.96-VERTEX.y);
			p.z += fall*(0.08*sin(fas*2.0)*amp-0.12*amp);
		} else if (original == 28) {
			vridz(p,n,led,sign(led.x)*(.046*andas*rorelse + 0.18*min(amp,1.0)));
		} else if (original == 29) {
			vridz(p,n,led,0.08*andas*rorelse+0.22*sin(fas)*amp);
		} else if (ben == 6) { float l = clamp((led.y - VERTEX.y) * 1.1, 0.0, 1.0); float bak = min(amp, 1.6) * 0.42 + (pose > 1.5 && pose < 2.5 ? 0.55 : 0.0) + (pose > 0.5 && pose < 1.5 ? 0.9 : 0.0); vridx(p, n, led, -(bak * l + sin(t * 5.0 - VERTEX.y * 4.0) * 0.07 * l * (0.4 + min(amp, 1.5)) * rorelse)); vridz(p, n, led, sin(t * 2.2) * 0.05); }
		if (ben == 11 || ben == 12) { float sidv = ben == 11 ? -1.0 : 1.0; float l = abs(VERTEX.x - led.x); float oppna = pose > 1.5 && pose < 2.5 ? 1.35 : 0.0; vridz(p, n, led, sidv * (oppna + sin(fas * 1.0 - l * 0.25) * (0.12 + 0.3 * min(amp, 1.2)))); }
		if (ben == 13) { vridy(p, n, led, t * 1.2); }
		if (ben == 16) {
			// Only the trailing edge can flutter. The leading edge is held by the stays.
			float fri = smoothstep(0.08,0.51,0.52-0.4*pow(abs(p.x)/1.87,2.0)-p.z);
			p.y += fri*(0.012+min(0.02,length(vind)*0.004))*sin(6.7*t+p.x*4.8)*rorelse;
		}
		if (ben == 15) { vridy(p, n, led, t * 1.5); p.y += sin(t * 2.0) * 0.14; }
		if (ovre || (hand >= 12 && !uben) || original == 20 || original == 28 || (!ledad && ben == 0 && VERTEX.y > 0.8 && VERTEX.y < 2.0)) { vridy(p, n, vec3(0.0), -sv); }
		vridx(p, n, vec3(0.0, 0.9, 0.0), -(lut + hv * 0.6) * ((uben && pose < 1.5) ? 0.0 : 1.0));
		p.y += sank;
		if (vrid != 0.0) { vridy(p, n, vec3(0.0), vrid); }
		if (pose > 5.5 && pose < 6.5) { p.y -= 0.22; vridx(p, n, vec3(0.0, 0.62, 0.0), -t * 12.5); }
		if (pose > 6.5 && pose < 7.5) { vridx(p, n, vec3(0.0), PI * 0.5 - 0.04); p.y += 0.17; }
		// The placement tilts everything level with the ground, see Grupp::on_slope.
		// Undo that above the knees and bend them enough for the lower foot.
		vec2 slope = vec2(MODEL_MATRIX[0].y, MODEL_MATRIX[2].y);
		p.y -= dot(slope, p.xz) * smoothstep(0.12, 0.8, p.y) + (0.09 * abs(slope.x) + 0.05 * abs(slope.y)) * smoothstep(0.0, 0.5, p.y);
		if (pose > 9.5) { p.y -= 1.15; }
		else if (pose > 8.5) { p.y -= 3.1; }
	} else {
		if (ben == 17) { vridx(p,n,led,-fas); }
		if (ben == 18) { vridx(p,n,led,kna > 1.5 ? 0.93*(1.0-amp) : kna*1.21*amp); }
		if (ben == 19) {
			// Local +Z between two end points. The cross section turns with the line.
			float lutning = atan(amp, max(fas,0.0001));
			p.z *= length(vec2(fas,amp));
			vridx(p,n,vec3(0.0),lutning);
		}
		if (ben == 13) { vridy(p, n, led, t * 0.7); }
		// Grove instances (34, 0, 200, 0) carry flex and rigid base in CUSTOM0.xy.
		// Use one displacement per position, including stems, flowers and luminous tips.
		if (ben == 0 && pose == 200.0 && fas == 34.0) {
			bool tree = led.y > 0.0;
			float h = tree ? max(0.0, VERTEX.y - led.y) : VERTEX.y;
			if (led.x > 0.0 && h != 0.0) {
				// Return the world wind to local space without scaling it twice.
				vec3 breeze = vec3(vind.x, 0.0, vind.y) * mat3(MODEL_MATRIX);
				breeze /= max(length(MODEL_MATRIX[0].xyz), 0.001);
				float phase = dot(MODEL_MATRIX[3].xz, vec2(0.22, 0.13)) + fro * 1.6;
				// A herb bends in one piece so the flowers stay on its stalk.
				// The wider crown of a tree catches gusts at different times.
				float gust = 0.62 + 0.29 * sin(TIME * 1.7 + phase - (tree ? h * 0.37 : 0.0));
				gust += 0.09 * sin(TIME * 3.8 + phase + (tree ? VERTEX.x * 2.3 + h : 0.0));
				vec2 lean = breeze.xz * (led.x * gust * rorelse);
				// Soft plants part around the player. Derive pressure from the
				// root so petals and leaves stay attached at the same bend.
				if (!tree) {
					vec3 gap = MODEL_MATRIX[3].xyz - spelare;
					float range2 = dot(gap, gap);
					if (range2 < 1.21) {
						float pressure = (1.0 - smoothstep(0.06, 1.21, range2)) * rorelse;
						vec3 local_push = vec3(gap.x, 0.0, gap.z) * mat3(MODEL_MATRIX);
						lean += local_push.xz * (min(1.0, led.x * 10.0) * pressure)
							/ max(length(local_push.xz), 0.26);
						p.y -= 0.32 * pressure * h;
					}
				}
				p.xz += lean * h;
				n.y -= dot(n.xz, lean);
				n = normalize(n);
				// Vary crown spread and lean while leaving the trunk footprint in place.
				if (tree) {
					float shape = fro - 0.5;
					p.xz += shape * (VERTEX.xz * vec2(0.24, -0.15) * smoothstep(0.0, 2.5, h) + vec2(0.055, 0.031) * h);
				}
			}
		} else if (yta == 5) { vec3 v = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; float h = max(VERTEX.y - 0.5, 0.0); p.xz += (vind * (0.5 + 0.5 * sin(TIME * 1.3 + v.x * 0.2 + VERTEX.y * 0.4)) + vec2(sin(TIME * 2.7 + VERTEX.x * 2.0 + v.z), cos(TIME * 2.3 + VERTEX.z * 2.0)) * 0.35) * 0.018 * h * rorelse; }
		if (yta == 1 && ben == 6) { p.z += sin(TIME * 3.0) * 0.1; }
	}
	if (ben == 14) {
		// Hanging cloth is pinned along the top and swings as one piece.
		float drop = led.x / max(led.y, 0.01), at = dot((MODEL_MATRIX * vec4(VERTEX, 1.0)).xz, vec2(0.31, 0.23));
		vec3 bris = vec3(vind.x, 0.0, vind.y) * mat3(MODEL_MATRIX);
		float gust = 0.55 + 0.3 * sin(TIME * 1.7 + at) + 0.15 * sin(TIME * 4.3 + at * 3.0 - led.x * 2.5);
		// Folds run across the sheet as well as down it.
		gust *= 1.0 + 0.55 * sin((VERTEX.x + VERTEX.z) * 2.7 - TIME * 3.1 + at + led.x * 1.4);
		vec2 push = bris.xz * 0.05 * gust;
		p.xz += push / max(1.0, length(push) / 0.45) * led.x * drop * rorelse;
	}
	if (yta == 17) {
		// Each household draws its blind at its own moment.
		float when = fract(sin(led.y * 78.2) * 437.5) * 0.35;
		p.y = mix(led.y, p.y, smoothstep(0.30 + when, 0.62 + when, lampor));
	}
	bar = pose == 200.0 ? (fas == 34.0 ? 2.0 : 1.0) : 0.0;
	pensel = VERTEX;
	plats = nara_plats(MODEL_MATRIX, p);
	VERTEX = p; NORMAL = n;
	vec3 f = CUSTOM1.rgb; glod = 0.0;
	if (yta == 1) { f *= COLOR.rgb * 1.12 + 0.03; }
	else if (yta == 2) { float h = fract(fro * 7.31); f = mix(mix(vec3(0.98, 0.8, 0.67), vec3(0.78, 0.55, 0.4), smoothstep(0.2, 0.6, h)), vec3(0.42, 0.27, 0.19), smoothstep(0.55, 0.95, h)); }
	else if (yta == 3) { float h = fract(fro * 13.7); f = h < 0.3 ? vec3(0.24, 0.15, 0.11) : h < 0.5 ? vec3(0.55, 0.3, 0.14) : h < 0.68 ? vec3(0.87, 0.7, 0.4) : h < 0.82 ? vec3(0.13, 0.12, 0.16) : h < 0.92 ? vec3(0.72, 0.3, 0.14) : vec3(0.8, 0.8, 0.84); f *= 0.9 + 0.2 * CUSTOM1.a; }
	else if (yta == 4) { glod = 1.0; }
	else if (yta == 5) { f *= COLOR.rgb; }
	else if (yta == 6) {
		if (sjal == 1) { f = vec3(0.812,0.231,0.165); }
		else if (sjal == 2) { f = vec3(0.282,0.737,0.878); }
		else if (sjal == 3) { f = vec3(0.565,0.376,0.792); }
	}
	else if (yta == 10) {
		f = mix(f, vec3(1.0,0.31,0.05),amp);
		glod = 0.9*smoothstep(0.34,1.0,amp);
	} else if (yta == 11) {
		f = mix(f, vec3(0.33,0.94,0.83),amp);
		glod = 0.18 + 0.25*amp + 0.35*amp*fas;
	}
	materialtyp = yta == 19 ? 16.3 : float(yta); // the hearth pane is a lamp pane that stays lit
	if (yta == 0) {
		// Bare faces tell timber from stone by their pigment: brown has a grain, grey has grit.
		float top = max(f.r, max(f.g, f.b)), low = min(f.r, min(f.g, f.b));
		if (f.r >= f.g && f.g >= f.b * 0.92 && top - low > 0.34 * top && top < 0.68) { materialtyp = 21.0; }
		else if (top > 0.36 && top - low < (top > 0.66 ? 0.46 : 0.34) * top) { materialtyp = 22.0; }
	}
	blixt = (fl & 32) != 0 ? 1.0 : 0.0; is_ = frusen ? 1.0 : (fl & 8) != 0 ? 0.35 : 0.0;
	if ((fl & 1) != 0) { f = mix(f, vec3(1.0, 0.45, 0.12), 0.25); }
	if ((fl & 2) != 0) { f *= 0.72; }
	ute_i_det = (fl & 16) != 0 && bar < 0.5 ? 1.0 : 0.0;
	farg = lin(f);
}
void fragment() {
#ifdef BODY
	// A body pressed against the camera thins out, so it never hides the fight behind it.
	if (!IN_SHADOW_PASS) {
		vec2 cell = floor(mod(FRAGCOORD.xy, 4.0));
		if (fract(dot(cell, vec2(0.4375, 0.6875)) + 0.03) > smoothstep(0.9, 2.3, -VERTEX.z)) { discard; }
	}
#endif
	vec3 f = mix(farg, vec3(0.45, 0.78, 0.95), is_ * 0.72);
	if (materialtyp > 5.5 && materialtyp < 11.5) {
		// A line follows the cross thread of the weave. Fade it out before the pixel limit.
		vec2 q = vec2(pensel.x+pensel.z*0.82,pensel.y);
		float strimma = (q.y*2.0+q.x*0.32)*95.0;
		float vikt = 1.0-smoothstep(0.6,2.4,fwidth(strimma));
		float ton = sin(strimma+sin(q.x*20.0))*vikt;
		f *= 1.0 + 0.041*ton;
	}
	// Paint sits on the object and follows it. Skin and small tools keep a lighter touch.
	f = penslat(f, vec2(pensel.x + pensel.z * 0.7, pensel.y + pensel.z * 0.3) * 0.45, 0.20);
	bool roof = materialtyp > 17.5 && materialtyp < 18.5;
	bool metal = abs(materialtyp - 7.0) < 0.5 || abs(materialtyp - 20.0) < 0.5;
	if (metal) {
		// A painter's metal: a pale sky, a dark line at the horizon and warm ground below.
		vec3 ray = mat3(INV_VIEW_MATRIX) * reflect(-VIEW, NORMAL);
		float h = ray.y + (texture(penslar, pensel.xz * 0.9 + pensel.y * 0.7).g - 0.5) * 0.7;
		float line = 1.0 - smoothstep(0.0, 0.26, abs(h + 0.06));
		vec3 sky = materialtyp > 10.0 ? vec3(0.62, 0.70, 0.82) : vec3(1.0, 0.88, 0.58);
		f *= mix(0.62, 1.12, smoothstep(-0.7, 0.5, h)) * (1.0 - 0.52 * line);
		f = mix(f, lin(sky), smoothstep(0.30, 0.85, h) * (materialtyp > 10.0 ? 0.34 : 0.42));
	}
	float near_eye = 1.0 - smoothstep(6.0, 26.0, -VERTEX.z);
	float raised = 0.0;
	gloss = 0.0;
	if (materialtyp > 20.5 && near_eye > 0.0) {
		vec2 q = vec2(pensel.x + pensel.z, pensel.y + pensel.z * 0.3);
		if (materialtyp > 21.5) {
			// Grit and pits in cut stone.
			float grit = texture(penslar, q * 1.7).b + texture(penslar, q.yx * 3.1).r - 1.0;
			f *= 1.0 + near_eye * (0.13 * grit - 0.05 * smoothstep(0.20, 0.34, -grit));
			// Trowel and chisel leave broad dents, grit stands up between them.
			float dent = texture(penslar, q * 0.55).g - 0.5;
			raised = near_eye * (0.011 * grit + 0.060 * dent);
			gloss = near_eye * smoothstep(0.05, -0.30, grit) * 0.5;
			f *= 1.0 + near_eye * 0.22 * dent;
		} else {
			// Long fibres and a darker knot here and there.
			float fibre = texture(penslar, q * vec2(2.9, 0.42)).r - 0.5;
			f *= 1.0 + near_eye * (0.42 * fibre - 0.16 * smoothstep(0.66, 0.80, texture(penslar, q * 0.55).g));
			raised = near_eye * 0.020 * fibre;
			gloss = near_eye * smoothstep(-0.1, 0.3, fibre) * 0.35;
		}
	}
	if (materialtyp > 20.5 && bar > 0.5 && bar < 1.5) {
		// Damp climbs from the ground. Walls darken there and moss takes the lowest stones.
		float creep = pensel.y + (texture(penslar, vec2(pensel.x + pensel.z, pensel.y) * 0.31).g - 0.5) * 0.9;
		f *= mix(0.62, 1.0, smoothstep(-0.25, 0.75, creep));
		f = mix(f, lin(vec3(0.34, 0.43, 0.20)) * (0.75 + 0.6 * texture(penslar, pensel.xz * 1.9 + pensel.y).b), 0.55 * (1.0 - smoothstep(-0.05, 0.42, creep)) * (1.0 - nedfall.a));
	}
	if (!metal) { NORMAL = bumped(NORMAL, VERTEX, raised); }
	if (nedfall.a > 0.0 && (roof || bar > 0.5 && (materialtyp < 12.5 || materialtyp > 19.5))) {
		// shortcut: a level face on a placed model may be a floor, so only pitched
		// ones hold snow. Town roofs carry their own flag. Flag these too if it shows.
		float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
		float hold = roof || bar > 1.5 ? 1.0 : 1.0 - step(0.985, up);
		float drift = texture(penslar, plats * 0.19).g + texture(penslar, plats * 0.61).b * 0.5 - 0.75;
		f = mix(f, nedfall.rgb * (1.0 + drift * 0.35), smoothstep(0.24, 0.48, up + drift * 0.42) * hold * nedfall.a);
	}
	if (ute_i_det * nedfall.a > 0.0) {
		float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
		f = mix(f, nedfall.rgb, nedfall.a * smoothstep(0.50, 0.78, up + 0.35 * texture(penslar, pensel.xz * 1.9).g - 0.14));
	}
#ifdef FAR
	f = ute(f, plats);
#else
	// A lamp-lit room keeps its colours after dark.
	shelter = indoors((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, mat3(INV_VIEW_MATRIX) * NORMAL);
	if (shelter == vec3(1.0)) { f = ute(f, plats); }
	AO = min(1.0, dot(shelter, vec3(0.3, 0.5, 0.2)));
#endif
	ALBEDO = f; ROUGHNESS = mix(0.95, 0.15, is_); SPECULAR = is_ * 0.6;
	if (abs(materialtyp-7.0) < 0.5) {
		ROUGHNESS = 0.31;
		SPECULAR = 0.46;
	} else if (abs(materialtyp - 20.0) < 0.5) {
		ROUGHNESS = 0.42;
		SPECULAR = 0.40;
	}
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = farg * glod * 1.7 + vec3(1.0, 0.95, 0.85) * blixt * 0.55 + f * rim * 0.12 + f * bounce((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	if (abs(materialtyp - 13.0) < 0.5) {
		// Gas tubes keep the saturated colour of the sign even in sunlight.
		ALBEDO = farg * 0.23;
		EMISSION = farg * 1.15;
	}
	if (materialtyp > 14.5 && materialtyp < 17.5) {
		vec3 n = NORMAL;
		if (materialtyp < 16.5) {
			// Old glass, uneven in the frame, holding a piece of the sky.
			vec3 ray = mat3(INV_VIEW_MATRIX) * reflect(-VIEW, n);
			float edge = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 3.0);
			float wave = texture(penslar, plats * 0.21 + pensel.y * 0.33).g - 0.5;
			float sky = smoothstep(-0.25, 0.75, ray.y + wave * 0.5);
			float day = 1.0 - lampor;
			ALBEDO = mix(vec3(0.030, 0.032, 0.045), vec3(0.20, 0.32, 0.42), sky * 0.6) * (0.35 + 0.65 * day);
			EMISSION = mix(vec3(0.05, 0.075, 0.10), vec3(0.34, 0.47, 0.56), sky) * (0.22 + 0.7 * edge) * day;
			ROUGHNESS = 0.2; SPECULAR = 0.6;
		}
		if (materialtyp > 15.5) {
			// Lamplight gathers low on the paper and fades toward the head.
			// Seen from its own room the pane is dark. The light is on this side of it.
			vec3 pane = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
			float lamp = within(CAMERA_POSITION_WORLD, 0.0) && within(pane, 0.5) ? 0.0 : smoothstep(0.35, 0.8, lampor);
			if (materialtyp > 16.2 && materialtyp < 16.45) { lamp = max(lamp, 0.72); }
			float paper = 0.80 + 0.45 * (texture(penslar, vec2(pensel.x + pensel.z, pensel.y) * 0.37).b - 0.2);
			ALBEDO = mix(ALBEDO, farg * 0.30, lamp);
			EMISSION = mix(materialtyp > 16.5 ? vec3(0.0) : EMISSION, farg * paper * 1.05, lamp);
		}
	}
	if (abs(materialtyp - 14.0) < 0.5) {
		ROUGHNESS = 0.27;
		SPECULAR = 0.71;
		METALLIC = 0.54;
		EMISSION += f * rim * 0.22;
	}
#ifdef FAR
	ALBEDO = both(ALBEDO, malat(NORMAL, mat3(VIEW_MATRIX) * sunward, 1.0, sunlight * PI, true, VIEW_MATRIX)) + EMISSION;
	EMISSION = vec3(0.0);
#endif
}
#ifndef FAR
void light() {
	DIFFUSE_LIGHT += malat(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX) * (LIGHT_IS_DIRECTIONAL ? mix(shelter, vec3(1.0), ATTENUATION) : vec3(1.0));
	if (abs(materialtyp-14.0) < 0.5) {
		float sheen = pow(max(0.0,dot(NORMAL,normalize(LIGHT+VIEW))),60.0);
		SPECULAR_LIGHT += vec3(0.84,0.94,1.0)*sheen*ATTENUATION*LIGHT_COLOR*0.52;
	}
	if (abs(materialtyp-7.0) < 0.5) {
		float glans = pow(max(0.0,dot(NORMAL,normalize(LIGHT+VIEW))),42.0);
		SPECULAR_LIGHT += vec3(1.0,0.83,0.54)*glans*ATTENUATION*LIGHT_COLOR*0.55;
	}
	if (gloss > 0.01 && LIGHT_IS_DIRECTIONAL) {
		// Worn spots answer the sun. The rough grain round them does not.
		SPECULAR_LIGHT += vec3(1.0, 0.93, 0.80) * gloss * pow(max(0.0, dot(NORMAL, normalize(LIGHT + VIEW))), 22.0) * ATTENUATION * LIGHT_COLOR * 0.22;
	}
	if (materialtyp > 19.5 && materialtyp < 21.5) {
		// Forged iron takes a cold, small light. Oiled timber a wide and quiet one.
		bool iron = materialtyp < 20.5;
		float glans = pow(max(0.0, dot(NORMAL, normalize(LIGHT + VIEW))), iron ? 26.0 : 9.0);
		SPECULAR_LIGHT += (iron ? vec3(0.78, 0.88, 1.0) * 0.34 : vec3(1.0, 0.86, 0.66) * 0.035) * glans * max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION * LIGHT_COLOR;
	}
}
#endif

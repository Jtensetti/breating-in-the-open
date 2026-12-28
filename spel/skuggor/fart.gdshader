shader_type canvas_item;
render_mode unshaded;
uniform sampler2D frame : hint_screen_texture, filter_linear, repeat_disable;
uniform vec2 turn;
uniform float run;
void fragment() {
	vec2 center = SCREEN_UV - vec2(.5);
	float peripheral = smoothstep(.10,.59,length(center));
	vec2 drift = (turn + center*run)*peripheral;
	vec3 c = textureLod(frame,SCREEN_UV,0.).rgb*0.30;
	for (int k=1; k<4; k++) {
		vec2 d=drift*float(k)*0.33333;
		c+=(textureLod(frame,SCREEN_UV+d,0.).rgb+textureLod(frame,SCREEN_UV-d,0.).rgb)*(0.175-float(k)*0.02916667);
	}
	COLOR=vec4(c,1.);
}

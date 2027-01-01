shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
global uniform vec2 vind;
global uniform float rorelse;
#include "ljus.gdshaderinc"
varying vec3 world;
varying float material;
varying vec3 tint;
void vertex() {
    world=VERTEX;
    material=INSTANCE_CUSTOM.x;
    tint=COLOR.rgb;
    if (material>0.8 && material<1.2) {
        float a=TIME*1.95-dot(world.xz,normalize(vind+vec2(0.001)))*0.81;
        float wave=sin(a)*0.55+sin(a*1.4+world.y*2.7)*0.19+0.65;
        vec3 sway=vec3(vind.x*wave,sin(a*2.1)*length(vind)*0.22,vind.y*wave);
        world+=sway*rorelse*INSTANCE_CUSTOM.y;
        VERTEX=world;
    }
}
void fragment() {
    vec2 uv=world.xz+world.y*vec2(0.52,0.91);
    vec2 q=vec2(world.x*0.8+world.z*0.6,world.y+(world.z*0.8-world.x*0.6)*0.35);
    vec3 s=texture(penslar,q*0.31).rgb;
    float brush=s.b*1.55;
    vec3 f=ute(penslat(tint*0.93,q*0.23,0.16),world.xz);
    // Darken the contact with the ground. A matt surface has a cool shaded side.
    float bas = smoothstep(329.92,330.75,world.y);
    f *= mix(vec3(0.84,0.86,0.89),vec3(1.),bas);
    float rim=1.-abs(dot(NORMAL,VIEW));
    if (material>0.8 && material<1.2) {
        float flack=s.b*0.18+texture(penslar,uv*0.05).g*0.20;
        f*=mix(vec3(0.76,0.63,0.53),vec3(1.32,1.55,1.28),flack+rim*0.24);
        EMISSION=f*0.095;
    } else if (material>1.8 && material<2.2) {
        f*=0.86+0.17*sin(brush*1.6+0.8);
        EMISSION=f*(0.09+0.22*pow(rim,2.0));
    } else if (material>2.8) {
        // Lit glass answers the dark instead of fading with it.
        f=tint*0.93;
        EMISSION=f*mix(vec3(0.62),vec3(1.45,0.98,0.52),molnskugga.w);
    }
    ALBEDO=f; ROUGHNESS=0.88; SPECULAR=0.0;
}
void light() {
    float brass=material>1.8 && material<2.2 ? 0.6*pow(max(0.,dot(normalize(LIGHT+VIEW),NORMAL)),36.) : 0.;
    DIFFUSE_LIGHT += malat(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,VIEW_MATRIX)+brass*LIGHT_COLOR*ATTENUATION/PI;
}

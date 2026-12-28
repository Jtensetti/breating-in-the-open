shader_type spatial;
render_mode cull_disabled;
global uniform vec2 vind;
global uniform float rorelse;
varying vec3 world;
varying float material;
varying vec3 tint;
float hash(vec2 p) {
    vec3 v = fract(p.xyx * vec3(0.1031,0.1030,0.0973));
    v += dot(v,v.yzx + 33.33);
    return fract((v.x+v.y)*v.z);
}
float grain(vec2 p) {
    vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.)),f.x),f.y);
}
void vertex() {
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    material=INSTANCE_CUSTOM.x;
    tint=COLOR.rgb;
    if (material>0.8 && material<1.2) {
        float a=TIME*1.95-dot(world.xz,normalize(vind+vec2(0.001)))*0.81;
        float wave=sin(a)*0.55+sin(a*1.4+world.y*2.7)*0.19+0.65;
        vec3 sway=vec3(vind.x*wave,sin(a*2.1)*length(vind)*0.22,vind.y*wave);
        world+=sway*rorelse*INSTANCE_CUSTOM.y;
        VERTEX=(inverse(MODEL_MATRIX)*vec4(world,1.)).xyz;
    }
}
void fragment() {
    vec2 uv=world.xz+world.y*vec2(0.52,0.91);
    float brush=grain(uv*vec2(5.,12.))+0.55*grain(uv*35.);
    vec3 f=tint*(0.915+brush*0.095);
    float rim=1.-abs(dot(NORMAL,VIEW));
    if (material>0.8 && material<1.2) {
        f=mix(f,f*vec3(1.14,1.04,0.84),rim);
        EMISSION=f*0.135;
    } else if (material>1.8 && material<2.2) {
        f*=0.86+0.17*sin(brush*1.6+0.8);
        EMISSION=f*(0.09+0.22*pow(rim,2.0));
    } else if (material>2.8) {
        EMISSION=f*0.78;
    }
    ALBEDO=f; ROUGHNESS=0.88; SPECULAR=0.0;
}
void light() {
    float a=dot(NORMAL,LIGHT);
    float sun=smoothstep(-0.3,0.84,a);
    float brass=material>1.8 && material<2.2 ? 0.6*pow(max(0.,dot(normalize(LIGHT+VIEW),NORMAL)),36.) : 0.;
    DIFFUSE_LIGHT += (sun+brass)*LIGHT_COLOR*ATTENUATION/PI;
}

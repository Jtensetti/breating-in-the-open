shader_type spatial;
render_mode cull_disabled;
uniform bool fall=false;
varying vec3 p;
void vertex() {
    p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    if(!fall) VERTEX.y += sin(p.x*3.1+p.z*4.8-TIME*3.1)*0.009;
}
float hash(vec2 uv) { vec3 v=fract(uv.xyx*vec3(.1031,.103,.097));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z); }
float noise(vec2 p0) {
    vec2 i=floor(p0),f=fract(p0); f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
void fragment(){
    vec2 q=fall?vec2(p.y+TIME*4.,p.z):p.xz-vec2(TIME*.85,0.);
    float n=noise(q*vec2(1.6,6.1))*.58+noise(q*vec2(3.2,12.)+TIME*.45)*.42;
    float shore=smoothstep(1.16,1.48,abs(p.z-307.)+n*.14);
    float white=smoothstep(.71,.81,n+.25*shore);
    float ripple=sin(14.*n+q.x*3.)*.06;
    vec3 c=mix(vec3(.045,.34,.39),vec3(.27,.83,.76),n+shore*.2+ripple);
    c=mix(c,vec3(.86,1.,.98),white*.83);
    ALBEDO=c; EMISSION=c*.17;
    ROUGHNESS=.23; SPECULAR=.55;
    ALPHA=fall ? (.42+.48*n)*smoothstep(284.,317.,p.y) : .74+white*.24;
}

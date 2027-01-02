// Veyr near-detail baker. Object-space hemispherical visibility by orthographic
// depth projection. Soft radius, no scene light or ground baked into the dye.
#include <vector>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <limits>
struct V {
    float x,y,z;
    V operator-(const V&r) const {return {x-r.x,y-r.y,z-r.z};}
    V operator*(float v) const {return {x*v,y*v,z*v};}
    float dot(V b) const {return x*b.x+y*b.y+z*b.z;}
    V cross(V b) const {return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    V unit() const {return *this*(1.f/std::max(1e-10f,std::sqrt(dot(*this))));}
};
extern "C" int bake(int n,const V *pos,const V *normal,int nf,const uint32_t *idx,float *ao,int rays,int w,float radius) {
    if(n<=0||nf<=0||rays<=0||w<32||radius<=0) return 1;
    for(int i=0;i<3*nf;i++) if(idx[i]>=uint32_t(n)) return 2;
    std::vector<V> projected(n);
    std::vector<float> zbuffer(w*w), tot(n,0.f), shadow(n,0.f);
    for(int j=0;j<rays;j++){
        float y=(j+.5f)*2/rays-1, r=std::sqrt(1-y*y), a=j*2.39996323f;
        V eye{r*std::cos(a), y, r*std::sin(a)}, right=eye.cross({0,1,0}).unit(), up=right.cross(eye).unit();
        float xmin=1e9f,ymin=1e9f,xmax=-1e9f,ymax=-1e9f;
        for(int i=0;i<n;i++){
            V v={pos[i].dot(right),pos[i].dot(up),pos[i].dot(eye)};
            projected[i]=v; xmin=std::min(xmin,v.x);xmax=std::max(xmax,v.x);ymin=std::min(ymin,v.y);ymax=std::max(ymax,v.y);
        }
        float scale=(w-4)/std::max({.1f,xmax-xmin,ymax-ymin});
        for(V&v:projected){v.x=(v.x-xmin)*scale+2;v.y=(v.y-ymin)*scale+2;}
        std::fill(zbuffer.begin(),zbuffer.end(),-1e9f);
        for(int i=0;i<nf;i++){
            V a=projected[idx[3*i]],b=projected[idx[3*i+1]],c=projected[idx[3*i+2]];
            int x0=int(std::ceil(std::min({a.x,b.x,c.x}))),x1=int(std::max({a.x,b.x,c.x}));
            int y0=int(std::ceil(std::min({a.y,b.y,c.y}))),y1=int(std::max({a.y,b.y,c.y}));
            V u=b-a,v=c-a;
            float det=u.x*v.y-u.y*v.x;
            if(std::abs(det)<1e-8f)continue;
            float inv=1/det;
            for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){
                float s=((x-a.x)*v.y-(y-a.y)*v.x)*inv,t=((y-a.y)*u.x-(x-a.x)*u.y)*inv;
                if(s>=0&&t>=0&&s+t<=1)zbuffer[y*w+x]=std::max(zbuffer[y*w+x],a.z+s*u.z+t*v.z);
            }
        }
        for(int i=0;i<n;i++){
            float c=normal[i].dot(eye); if(c<=0) continue;
            const auto v=projected[i];
            float delta=zbuffer[int(v.y+.5f)*w+int(v.x+.5f)]-v.z;
            float bias=.0009f+1.25f/(scale*std::max(.18f,c));
            tot[i]+=c; if(delta>bias)shadow[i]+=c*std::min(1.f,(delta-bias)/.004f)*radius/(radius+delta);
        }
    }
    for(int i=0;i<n;i++)ao[i]=shadow[i]/std::max(tot[i],1e-5f);
    return 0;
}

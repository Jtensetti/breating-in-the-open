#include <vector>
#include <cmath>
#include <algorithm>
#include <cstdint>
struct V {float x,y,z;
V operator-(const V&r) const{return {x-r.x,y-r.y,z-r.z};}
float dot(V o)const{return x*o.x+y*o.y+z*o.z;}};
extern "C" void project(int n,const V*p,int nf,const uint32_t*ix,int rays,int w,unsigned char*seen){
std::vector<V> points(n);
std::vector<float> z(w*w);
std::vector<int> ids(w*w);
for(int j=0;j<rays;j++){
 float y=2.f*(j+.5)/rays-1,r=sqrt(1-y*y),a=2.39996323*j,si=sin(a),co=cos(a);
 V look{co*r,y,si*r},right{-si,0,co},up{-co*y,r,-si*y};
 for(int i=0;i<n;i++)points[i]={w*(.5f+p[i].dot(right)),w*(.5f+p[i].dot(up)),p[i].dot(look)};
 std::fill(z.begin(),z.end(),-100.f);std::fill(ids.begin(),ids.end(),-1);
 for(int i=0;i<nf;i++){
  V a=points[ix[3*i]],b=points[ix[3*i+1]],c=points[ix[3*i+2]],u=b-a,v=c-a;
  float det=u.x*v.y-u.y*v.x;
  if(fabs(det)<1e-8)continue;
  int l=std::max(0,(int)ceil(std::min({a.x,b.x,c.x}))),h=std::min(w-1,(int)std::max({a.x,b.x,c.x}));
  int d=std::max(0,(int)ceil(std::min({a.y,b.y,c.y}))),e=std::min(w-1,(int)std::max({a.y,b.y,c.y}));
  for(int yy=d;yy<=e;yy++)for(int x=l;x<=h;x++){
    float s=((x-a.x)*v.y-(yy-a.y)*v.x)/det,t=((yy-a.y)*u.x-(x-a.x)*u.y)/det;
    int k=yy*w+x;if(s>=0&&t>=0&&s+t<=1&&z[k]<a.z+s*u.z+t*v.z){z[k]=a.z+s*u.z+t*v.z;ids[k]=i;}
  }
 }
 for(int id:ids)if(id>=0)seen[id]=1;
}
}

// Orthographic diagnostic z-buffer. Coverage measures geometry including transparent wings.
#include <cmath>
#include <algorithm>
using namespace std;
struct P {float x,y,z;};
extern "C" void draw(int w,int h,int n,P *p,int *t,float *rgb,float *depth,unsigned char *out){
 for(int i=0;i<n;i++){
  P a=p[t[3*i]],b=p[t[3*i+1]],c=p[t[3*i+2]];
  int l=max(0,int(ceil(min({a.x,b.x,c.x})-.5))),r=min(w-1,int(floor(max({a.x,b.x,c.x})-.5)));
  int lo=max(0,int(ceil(min({a.y,b.y,c.y})-.5))),hi=min(h-1,int(floor(max({a.y,b.y,c.y})-.5)));
  if(l>r||lo>hi)continue;
  float ax=b.x-a.x,ay=b.y-a.y,bx=c.x-a.x,by=c.y-a.y,det=ax*by-ay*bx;
  if(abs(det)<1e-10)continue;
  unsigned char color[3];
  if(out){
   float az=b.z-a.z,bz=c.z-a.z,nx=ay*bz-az*by,ny=az*bx-ax*bz;
   float light=.49+.74*max(0.,(.37*nx+.61*ny+.70*det)*(det<0?-1:1)/sqrt(nx*nx+ny*ny+det*det));
   for(int j=0;j<3;j++)color[j]=min(255.,255.*pow(max(.0001f,light*rgb[3*i+j]),.454545));
  }
  for(int y=lo;y<=hi;y++)for(int x=l;x<=r;x++){
   float dx=x+.5-a.x,dy=y+.5-a.y,u=(by*dx-bx*dy)/det,v=(ax*dy-ay*dx)/det;
   if(u<0||v<0||u+v>1)continue;
   int j=y*w+x;float z=a.z+u*(b.z-a.z)+v*(c.z-a.z);
   if(z<depth[j]){
    depth[j]=z;
    if(out)copy(color,color+3,out+3*j);
   }
  }
 }
}

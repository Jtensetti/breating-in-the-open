// Endpoint-only edge contractions. Retained vertices have the original skin and
// exact original motion. Protect open edges, changing weights and garment rims.
// Tiny disconnected details are retired as whole islands, never random faces.
#include <algorithm>
#include <array>
#include <vector>
#include <map>
#include <cmath>
#include <queue>
#include <tuple>
#include <numeric>
using namespace std;
struct P {
 double x,y,z;
 P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
 double dot(P b)const{return x*b.x+y*b.y+z*b.z;}
 P cross(P b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double len()const{return sqrt(dot(*this));}
 P unit()const{double s=1/max(1e-18,len());return {x*s,y*s,z*s};}
};
struct Q {
 double m[4][4]={};
 void add(P n,P p,double w){
  double plane[4]={n.x,n.y,n.z,-n.dot(p)};
  for(int i=0;i<4;i++)for(int j=0;j<4;j++)m[i][j]+=w*plane[i]*plane[j];
 }
 void merge(const Q &b){for(int i=0;i<4;i++)for(int j=0;j<4;j++)m[i][j]+=b.m[i][j];}
 double cost(P p)const{
  double v[4]={p.x,p.y,p.z,1},s=0;
  for(int i=0;i<4;i++)for(int j=0;j<4;j++)s+=m[i][j]*v[i]*v[j];
  return max(0.,s);
 }
};
struct T {int i[3]; bool has(int v)const{return i[0]==v||i[1]==v||i[2]==v;}};
struct Vertex {Q q;vector<int> faces;int stamp=0;bool edge=false;};
using E=tuple<double,int,int,int,int>;
extern "C" int reduce_wardrobe(int n,int nf,P *p,T *t,int *section,double *importance,double *skin,int nj,int cap){
 vector<Vertex> v(n);
 vector<int> group(n);iota(group.begin(),group.end(),0);
 auto root=[&](int a){while(group[a]!=a){group[a]=group[group[a]];a=group[a];}return a;};
 auto normal=[&](const T &s){auto u=s.i;return (p[u[1]]-p[u[0]]).cross(p[u[2]]-p[u[0]]);};
 map<pair<int,int>,pair<int,int>> edges;
 vector<double> areas(nf);int count=0;
 for(int f=0;f<nf;f++){
  T &s=t[f];auto r=normal(s);areas[f]=.5*r.len();
  if(areas[f]<1.e-13){s.i[0]=-1;continue;}
  count++;
  for(int i=0;i<3;i++){
   int a=s.i[i],b=s.i[(i+1)%3];group[root(b)]=root(a);
   auto &e=edges[minmax(a,b)];e.first++;e.second=f;
   v[a].faces.push_back(f);
   v[a].q.add(r.unit(),p[a],sqrt(areas[f])*importance[a]);
  }
 }
 vector<vector<int>> islands(n);
 vector<double> area(n);vector<int> live(n);
 map<int,int> mainPart;
 for(int i=0;i<nf;i++)if(t[i].i[0]>=0){
  int g=root(t[i].i[0]);islands[g].push_back(i);live[g]++;area[g]+=areas[i];
 }
 for(int i=0;i<n;i++)if(area[i]>0){
  int s=section[i];if(!mainPart.count(s)||area[i]>area[mainPart[s]])mainPart[s]=i;
 }
 for(auto &it:edges)if(it.second.first==1){
  int a=it.first.first,b=it.first.second;P d=p[a]-p[b];
  auto h=d.cross(normal(t[it.second.second])).unit();
  for(int u:{a,b}){v[u].edge=true; v[u].q.add(h,p[u],1.6*d.len()*importance[u]);}
 }
 priority_queue<E,vector<E>,greater<E>> q;
 for(int i=0;i<n;i++)if(area[i]>0 && mainPart[section[i]]!=i){
  q.emplace(.018*pow(area[i],1.5)*importance[i],i,-1,0,0);
 }
 auto propose=[&](int a,int b){
  if(v[a].edge&&!v[b].edge)return;
  auto d=p[a]-p[b];double mix=0;
  for(int j=0;j<nj;j++)mix+=abs(skin[a*nj+j]-skin[b*nj+j]);
  double penalty=pow(d.len(),3)*(.001+.015*mix*mix);
  // A contracting ankle must retain the contact plane, even in a far cut.
  if(p[a].y<.001 && p[b].y>.002)penalty+=.01;
  q.emplace(v[a].q.cost(p[b])+importance[a]*penalty,a,b,v[a].stamp,v[b].stamp);
 };
 for(auto &it:edges){int a=it.first.first,b=it.first.second;propose(a,b);propose(b,a);}
 vector<int> near(n),links(n);int gen=0;
 auto removeFace=[&](int f){live[root(t[f].i[0])]--;t[f].i[0]=-1;count--;};
 while(count>cap&&!q.empty()){
  auto [cost,a,b,sa,sb]=q.top();q.pop();
  if(b<0){
   for(int f:islands[a])if(t[f].i[0]>=0)removeFace(f);
   continue;
  }
  if(v[a].stamp!=sa||v[b].stamp!=sb)continue;
  gen++;int shared=0;bool legal=true;
  for(int f:v[a].faces){
   T s=t[f];if(s.i[0]<0)continue;
   if(s.has(b)){shared++;for(int x:s.i)links[x]=gen;continue;}
   auto old=normal(s);
   for(int &x:s.i){near[x]=gen;if(x==a)x=b;}
   auto h=normal(s);
   if(old.dot(h)<.09*h.len()*old.len()||h.len()<1e-11){legal=false;break;}
  }
  if(live[root(a)]<=shared||!legal||shared==0||shared>2||(v[a].edge&&v[b].edge&&shared!=1))continue;
  int both=0;
  for(int f:v[b].faces){
   T s=t[f];if(s.i[0]<0||s.has(a))continue;
   int match=0;
   for(int x:s.i)if(near[x]==gen){if(links[x]!=gen)legal=false;match++;}
   if(match==2)both++;
  }
  if(!legal||both)continue;
  for(int f:v[a].faces){
   T &s=t[f];if(s.i[0]<0)continue;
   if(s.has(b)){removeFace(f);continue;}
   for(int &x:s.i)if(x==a)x=b;
   v[b].faces.push_back(f);
  }
  v[a].stamp++;v[b].stamp++;v[b].q.merge(v[a].q);
  gen++;
  for(int f:v[b].faces)if(t[f].i[0]>=0)for(int x:t[f].i)if(x!=b&&near[x]!=gen){
   near[x]=gen;propose(x,b);propose(b,x);
  }
 }
 return count;
}

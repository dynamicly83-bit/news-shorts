// 전사 30명. 맡은 거점만 계속 공격. 죽으면 가까운 아군 부활지점에서 30초 간격 부활 뒤 맡은 거점으로 복귀.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <random>
#include <vector>
using namespace std;
enum{ST,BS,FA,LM,GM};double D[14][5],GD[5][7];
struct Rng{uint64_t s;Rng(uint64_t x):s(x*0x9E3779B97F4A7C15ull+1){}double u(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)*(1.0/9007199254740992.0);}int n(int k){return (int)(u()*k);}};
struct P{int st,v;double t,hp;int tg;int row=0;double t0=0;};FILE*TR=0;
const double dt=0.2;double TTK=20;int FOC=0;double WAVE=30;
struct R{double win;int fc[5];double hold[2][5];double sc[2];};
R play(const int a[4],const int h[4],Rng&r){R o;memset(&o,0,sizeof o);for(int i=0;i<5;i++)o.fc[i]=-1;P p[2][15];
 const int*al[2]={a,h};for(int s=0;s<2;s++){int to[4]={s?FA:ST,BS,LM,GM},k=0;for(int g=0;g<4;g++)for(int j=0;j<al[s][g];j++){p[s][k]={0,to[g],D[s][to[g]]/14+1.5*r.u(),100,-1,s,0};k++;}}
 int ow[5],cb[5];double ct[5],ch[5];for(int i=0;i<5;i++)ow[i]=cb[i]=-1,ct[i]=ch[i]=0;double sc[2]={0,0},tk[2]={0,0},w0=r.u()*WAVE,T=0;int Q=0;
 for(;T<3600;Q++,T=Q*dt){int L[2][5][15],n[2][5]={};
  for(int s=0;s<2;s++)for(int i=0;i<15;i++){P&x=p[s][i];
   if(x.st==2&&x.t<=T){int b=5+s;double m=GD[x.v][5+s];for(int v=0;v<5;v++)if(ow[v]==s&&cb[v]<0&&GD[x.v][v]<m)m=GD[x.v][v],b=v;x.st=0;x.hp=100;x.row=7+b;x.t0=x.t+3;x.t=x.t+3+D[7+b][x.v]/14+1.5*r.u();}
   if(x.st==0&&x.t<=T)x.st=1,x.tg=-1;if(x.st==1)L[s][x.v][n[s][x.v]++]=i;}
  for(int v=0;v<5;v++){
   if(n[0][v]&&n[1][v]){double dm[2][15]={};for(int s=0;s<2;s++)for(int j=0;j<n[s][v];j++){P&x=p[s][L[s][v][j]];int e=1-s;bool ok=x.tg>=0&&p[e][x.tg].st==1&&p[e][x.tg].v==v;
      if(!ok)x.tg=FOC?L[e][v][0]:L[e][v][r.n(n[e][v])];dm[e][x.tg]+=100/TTK*dt*(1+1.8*(r.u()*2-1));}
     for(int s=0;s<2;s++)for(int j=0;j<n[s][v];j++){int i=L[s][v][j];P&x=p[s][i];x.hp-=dm[s][i];if(x.hp<=0){x.st=2;x.t=w0+ceil((T-w0)/WAVE+1e-9)*WAVE;}}ch[v]=0;}
   else{int s=n[0][v]?0:n[1][v]?1:-1;if(s>=0){for(int j=0;j<n[s][v];j++){P&x=p[s][L[s][v][j]];x.hp=min(100.,x.hp+4*dt);x.tg=-1;}
      if(!(ow[v]==s&&cb[v]<0)&&cb[v]!=s){if((ch[v]+=dt)>=10){ch[v]=0;if(o.fc[v]<0)o.fc[v]=s;if(ow[v]==s)cb[v]=-1;else cb[v]=s,ct[v]=T+60;}}else ch[v]=0;}}
   if(cb[v]>=0&&T>=ct[v])ow[v]=cb[v],cb[v]=-1;}
  static const double iv[6]={0,12,9,6,3,1},pt[6]={0,10,10,10,10,30};
  for(int s=0;s<2;s++){int b=0;for(int v=0;v<5;v++)if(ow[v]==s&&cb[v]<0)b++,o.hold[s][v]+=dt;if(b&&(tk[s]+=dt)>=iv[b]-1e-9)tk[s]=0,sc[s]+=pt[b];}
  if(TR&&Q%1==0){fprintf(TR,"%.1f %.0f %.0f",T,sc[0],sc[1]);for(int v=0;v<5;v++)fprintf(TR," %d %d %.2f",ow[v],cb[v],cb[v]>=0?(ct[v]-T)/60:0);for(int s=0;s<2;s++)for(int i=0;i<15;i++){P&x=p[s][i];fprintf(TR," %d %d %d %.3f %.0f",x.st,x.row,x.v,x.st==0?min(1.,max(0.,(T-x.t0)/(x.t-x.t0))):x.st==2?x.t-T:0,x.hp);}fputc('\n',TR);}
  if(sc[0]>=2000||sc[1]>=2000)break;}
 o.win=sc[1]>sc[0]?1:sc[0]>sc[1]?0:.5;for(int s=0;s<2;s++){o.sc[s]=sc[s];for(int v=0;v<5;v++)o.hold[s][v]/=T;}return o;}
int main(int c,char**v){FILE*f=fopen(v[1],"r");for(auto&x:D)for(double&y:x)if(fscanf(f,"%lf",&y)!=1)return 1;for(auto&x:GD)for(double&y:x)if(fscanf(f,"%lf",&y)!=1)return 1;
 int a[4],h[4];for(int i=0;i<4;i++)a[i]=atoi(v[3+i]),h[i]=atoi(v[7+i]);int sd=atoi(v[2]);
 if(c>11){for(int k=0;k<atoi(v[11]);k++){Rng r(sd+k);R o=play(a,h,r);printf("%d %.1f %.0f %.0f %d %d %d\n",sd+k,o.win,o.sc[0],o.sc[1],o.fc[BS],o.fc[LM],o.fc[GM]);}return 0;}
 Rng r(sd);TR=stdout;play(a,h,r);}
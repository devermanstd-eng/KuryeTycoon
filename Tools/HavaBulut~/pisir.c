// Hacimli bulut kartları: yoğunluk ızgarası + altı yönden ışık (6 yönlü ışık haritası). Çıktı: iki RGBA atlas (ham).
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef float f;typedef struct{f x,y,z;}V;
static V v(f x,f y,f z){V r={x,y,z};return r;}static V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static V mu(V a,f k){return v(a.x*k,a.y*k,a.z*k);}
static f cl(f x,f a,f b){return x<a?a:x>b?b:x;}static f ss(f a,f b,f x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static uint32_t H(int x,int y,int z,int s){uint32_t h=x*374761393u+y*668265263u+z*2147483647u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;return h^(h>>13);}
static f h1(int x,int y,int z,int s){return(H(x,y,z,s)&0xffffff)/16777215.f;}
static f gn(V p,int s){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);f a=p.x-X,b=p.y-Y,c=p.z-Z,u=a*a*a*(a*(a*6-15)+10),w=b*b*b*(b*(b*6-15)+10),t=c*c*c*(c*(c*6-15)+10);f r=0;for(int i=0;i<8;i++){int dx=i&1,dy=i>>1&1,dz=i>>2;uint32_t q=H(X+dx,Y+dy,Z+dz,s);f gx=(q&255)/127.5f-1,gy=(q>>8&255)/127.5f-1,gz=(q>>16&255)/127.5f-1;f d=gx*(a-dx)+gy*(b-dy)+gz*(c-dz);r+=d*(dx?u:1-u)*(dy?w:1-w)*(dz?t:1-t);}return r;}
static f wo(V p,int s){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);f m=9;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){f dx=X+i+h1(X+i,Y+j,Z+k,s)-p.x,dy=Y+j+h1(X+i,Y+j,Z+k,s+7)-p.y,dz=Z+k+h1(X+i,Y+j,Z+k,s+13)-p.z;f d=dx*dx+dy*dy+dz*dz;if(d<m)m=d;}return 1-fminf(sqrtf(m),1);}
static f pamuk(V p,int s){return wo(p,s)*.55f+wo(mu(p,2.1f),s+1)*.27f+wo(mu(p,4.3f),s+2)*.13f+wo(mu(p,8.7f),s+3)*.05f;}
static f fb(V p,int s){f r=0,a=.5f;for(int i=0;i<5;i++){r+=a*gn(p,s+i);p=mu(p,2.03f);a*=.5f;}return r;}
#define NX 224
#define NY 128
#define NZ 160
static f *D,*L[6];static const f SX=2.f,SY=1.143f,SZ=1.4286f;// kutu boyu (x -1..1)
static f oku(const f*G,V p){f x=(p.x/SX+.5f)*NX-.5f,y=(p.y/SY+.5f)*NY-.5f,z=(p.z/SZ+.5f)*NZ-.5f;if(x<0||y<0||z<0||x>=NX-1||y>=NY-1||z>=NZ-1)return 0;int X=x,Y=y,Z=z;f a=x-X,b=y-Y,c=z-Z;const f*q=G+((size_t)Z*NY+Y)*NX+X;const f*r=q+(size_t)NX*NY;
 f p0=(q[0]*(1-a)+q[1]*a)*(1-b)+(q[NX]*(1-a)+q[NX+1]*a)*b,p1=(r[0]*(1-a)+r[1]*a)*(1-b)+(r[NX]*(1-a)+r[NX+1]*a)*b;return p0*(1-c)+p1*c;}
#define KX 112
#define KY 64
#define KZ 80
static f okuK(const f*G,V p){f x=cl((p.x/SX+.5f)*KX-.5f,0,KX-1.01f),y=cl((p.y/SY+.5f)*KY-.5f,0,KY-1.01f),z=cl((p.z/SZ+.5f)*KZ-.5f,0,KZ-1.01f);int X=x,Y=y,Z=z;f a=x-X,b=y-Y,c=z-Z;const f*q=G+((size_t)Z*KY+Y)*KX+X;const f*r=q+(size_t)KX*KY;
 f p0=(q[0]*(1-a)+q[1]*a)*(1-b)+(q[KX]*(1-a)+q[KX+1]*a)*b,p1=(r[0]*(1-a)+r[1]*a)*(1-b)+(r[KX]*(1-a)+r[KX+1]*a)*b;return p0*(1-c)+p1*c;}
static int tur(int i){return i<22?0:i<30?1:2;}
int main(int ac,char**av){int W=atoi(av[1]),Hh=W*3/4,c0=atoi(av[2]),c1=atoi(av[3]);D=malloc(sizeof(f)*NX*NY*NZ);for(int i=0;i<6;i++)L[i]=malloc(sizeof(f)*KX*KY*KZ);
 const f eg=52*M_PI/180;V sag=v(1,0,0),ust=v(0,cosf(eg),sinf(eg)),bak=v(0,sinf(eg),-cosf(eg));/*kameraya doğru*/V yon[6]={sag,mu(sag,-1),ust,mu(ust,-1),mu(bak,-1),bak};
 for(int cc=c0;cc<c1;cc++){int t=tur(cc),s=cc*97+11;/*topaklar*/int n=0;static f T[400][4];
  #define RN(k) h1(k,cc,3,s)
  /*soy: 0 küçük pamuk, 1 uzun sıra, 2 yükselen kule, 3 parçalı, 4 yayvan, 5 iri küme, 6 kanca; her birinde sayılar da rastgele*/
  int soy=t?7+cc%4:(int[]){5,1,2,4,0,3,6,5,1,2,3,4,0,6,5,2,1,3,4,5,6,2}[cc];f by[4]={RN(901),RN(902),RN(903),RN(904)};f oyuk=.07f,parca=0;
  if(t<2){int ana,sy;f yay,der,kal,yuk=1,eg_=(by[0]-.5f)*.5f;switch(soy){case 0:ana=2+2*by[1];yay=.16f+.1f*by[2];der=.24f;kal=.27f;break;case 1:ana=6+3*by[1];yay=.66f;der=.16f;kal=.13f;eg_*=1.5f;break;case 2:ana=3+2*by[1];yay=.30f+.1f*by[2];der=.30f;kal=.23f;yuk=1.75f;break;case 3:ana=7+3*by[1];yay=.62f;der=.60f;kal=.155f;oyuk=.15f;parca=.032f;break;case 4:ana=8+3*by[1];yay=.62f;der=.62f;kal=.17f;yuk=.55f;oyuk=.10f;break;case 5:ana=6+3*by[1];yay=.50f;der=.46f;kal=.22f;yuk=1.15f;break;case 6:ana=7;yay=.52f;der=.1f;kal=.17f;break;
    case 7:ana=11;yay=.62f;der=.62f;kal=.23f;break;case 8:ana=9;yay=.52f;der=.55f;kal=.25f;yuk=1.45f;break;case 9:ana=13;yay=.68f;der=.50f;kal=.19f;yuk=.8f;oyuk=.12f;break;default:ana=10;yay=.60f;der=.70f;kal=.21f;yuk=1.1f;parca=.02f;}
   for(int i=0;i<ana;i++){f q=ana>1?i/(f)(ana-1)*2-1:0,x=q*yay+(RN(i*7)-.5f)*.22f,z=(RN(i*7+1)-.5f)*der+q*eg_*.6f,r=kal*(.72f+.62f*RN(i*7+2));if(soy==6){f a=q*1.4f+by[1]*6.283f;x=cosf(a)*yay*.85f;z=sinf(a)*yay*.62f;}r*=1-.34f*q*q*(by[3]>.35f?1:-.3f);f y=-.32f+r*(t?.5f:.62f);T[n][0]=x;T[n][1]=y;T[n][2]=z;T[n++][3]=r;}
   int a0=n;for(int g=0;g<3;g++){int bas=g==0?0:a0,son=n;int say=g==0?26+10*by[2]:g==1?66:104;for(int k=0;k<say&&n<390;k++){int e=bas+(int)(RN(1000*g+k*5+100)*(son-bas));f th=RN(1000*g+k*5+101)*6.283f,ph=acosf(1-RN(1000*g+k*5+102)*1.1f);f R=T[e][3],r=R*(.36f+.38f*RN(1000*g+k*5+103));V d=v(sinf(ph)*cosf(th),cosf(ph),sinf(ph)*sinf(th));f y=T[e][1]+d.y*R*.80f*yuk;if(y<-.32f)y=-.32f+.1f*r;if(y+r>.50f)y=.50f-r;f nx=T[e][0]+d.x*R*(.85f/sqrtf(fmaxf(yuk,1)));if(fabsf(nx)+r>.93f)nx=(.93f-r)*(nx>0?1:-1);T[n][0]=nx;T[n][1]=y;T[n][2]=T[e][2]+d.z*R*.8f;T[n++][3]=r;}a0=son;}}
  #pragma omp parallel for schedule(dynamic,4)
  for(int z=0;z<NZ;z++)for(int y=0;y<NY;y++)for(int x=0;x<NX;x++){V p=v(((x+.5f)/NX-.5f)*SX,((y+.5f)/NY-.5f)*SY,((z+.5f)/NZ-.5f)*SZ);f d;
   if(t<2){V w=ad(p,mu(v(gn(mu(p,3.1f),s+40),gn(mu(p,3.1f),s+41),gn(mu(p,3.1f),s+42)),.055f));f m=9;for(int i=0;i<n;i++){f a=w.x-T[i][0],b=w.y-T[i][1],c=w.z-T[i][2];f q=sqrtf(a*a+b*b+c*c)-T[i][3];if(q<m)m=q;}if(m>.09f){D[((size_t)z*NY+y)*NX+x]=0;continue;}
    f pk=pamuk(mu(p,t?6.5f:7.5f),s+60);f ince=fb(mu(p,13),s+80);f ge=fb(mu(p,2.6f),s+77);f k=-m+(pk-.50f)*.135f+ince*.05f+ge*oyuk*1.4f-parca;f taban=ss(-.345f,-.235f,p.y+gn(mu(p,4),s+90)*.05f);d=(.10f*ss(-.045f,.02f,k)*ss(-.05f,.35f,fb(mu(p,8),s+66)+.12f)+.90f*ss(0,t?.05f:.05f,k))*taban;d*=(.55f+.45f*ss(-.3f,.2f,p.y));}
   else{f ku=1-ss(.35f,.95f,sqrtf(p.x*p.x*1.05f+p.z*p.z*2.6f));V q=v(p.x*2.1f+p.z*.7f,p.y*4,p.z*5.5f-p.x*.5f);V ww=v(gn(mu(p,2.3f),s),gn(mu(p,2.3f),s+1),gn(mu(p,2.3f),s+2));q=ad(q,mu(ww,.9f));f a=fb(q,s+20)+.5f*fb(mu(q,2.7f),s+30);f kat=expf(-p.y*p.y/(2*.05f*.05f));d=ss(-.02f,.55f,a+.12f)*ku*kat*.35f;}
   D[((size_t)z*NY+y)*NX+x]=d;}
  f sig=t==1?26:t==2?7:20;
  #pragma omp parallel for schedule(dynamic,4)
  for(int z=0;z<KZ;z++)for(int y=0;y<KY;y++)for(int x=0;x<KX;x++){V p=v(((x+.5f)/KX-.5f)*SX,((y+.5f)/KY-.5f)*SY,((z+.5f)/KZ-.5f)*SZ);for(int k=0;k<6;k++){f to=0,h=.018f,r=.012f;for(int i=0;i<34;i++){to+=oku(D,ad(p,mu(yon[k],r)))*h;r+=h;h*=1.045f;}to*=sig;L[k][((size_t)z*KY+y)*KX+x]=.62f*expf(-to*1.25f)+.27f*expf(-to*.30f)+.11f*expf(-to*.08f);}}
  uint8_t*A=calloc(W*Hh,4),*B=calloc(W*Hh,4);f gen=1.0f;
  #pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<Hh;j++)for(int i=0;i<W;i++){f top[7]={0},al=0;for(int o=0;o<2;o++){f u=((i+.25f+.5f*o)/W*2-1)*gen,w=-((j+.75f-.5f*o)/Hh*2-1)*gen*.75f;V o0=ad(ad(mu(sag,u),mu(ust,w)),mu(bak,1.3f));o0.y-=.02f;f T_=1,h=.0095f;f acc[7]={0};for(f r=h*h1(i,j,o,5);r<2.6f&&T_>.01f;r+=h){V p=ad(o0,mu(bak,-r));f d=oku(D,p);if(d<.002f)continue;f a=1-expf(-d*sig*1.9f*h);for(int k=0;k<6;k++)acc[k]+=T_*a*okuK(L[k],p);T_*=1-a;}for(int k=0;k<6;k++)top[k]+=acc[k];al+=1-T_;}
   al*=.5f;/*kart kenarı: hiçbir şey kesik görünmesin*/f ke=fminf(fminf(i,W-1-i)/(W*.03f),fminf(j,Hh-1-j)/(Hh*.04f));f al2=al*cl(ke,0,1);uint8_t*a=A+(j*W+i)*4,*b=B+(j*W+i)*4;f in=al>.0005f?.5f/al:0;for(int k=0;k<4;k++)a[k]=cl(top[k]*in,0,1)*255+.5f;b[0]=cl(top[4]*in,0,1)*255+.5f;b[1]=cl(top[5]*in,0,1)*255+.5f;b[2]=0;b[3]=al2*255+.5f;}
  char ad_[64];sprintf(ad_,"a%02d.raw",cc);FILE*g=fopen(ad_,"wb");fwrite(A,4,W*Hh,g);fclose(g);sprintf(ad_,"b%02d.raw",cc);g=fopen(ad_,"wb");fwrite(B,4,W*Hh,g);fclose(g);free(A);free(B);fprintf(stderr,"%d ",cc);}}

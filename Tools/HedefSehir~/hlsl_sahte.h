// HedefToon.hlsl'i C++'ta derlemek için en küçük HLSL taklidi: önizleme oyundaki gölgelendirici koduyla çizilebilsin (-DHLSL)
#pragma once
#include <cmath>
#include <cstdint>
#include <algorithm>
namespace hl{typedef uint32_t uint;struct float2{float x,y;float2(){}float2(float a,float b):x(a),y(b){}};
struct float3{float x,y,z;float3(){}float3(float a,float b,float c):x(a),y(b),z(c){}};struct float4{float x,y,z,w;};
#define OP(o) inline float3 operator o(float3 a,float3 b){return float3(a.x o b.x,a.y o b.y,a.z o b.z);}inline float3 operator o(float3 a,float b){return float3(a.x o b,a.y o b,a.z o b);}
OP(+)OP(-)OP(*)OP(/)
#undef OP
inline float3&operator*=(float3&a,float3 b){a=a*b;return a;}inline float3&operator*=(float3&a,float b){a=a*b;return a;}
inline float saturate(float x){return x<0?0:x>1?1:x;}inline float lerp(float a,float b,float t){return a+(b-a)*t;}inline float3 lerp(float3 a,float3 b,float t){return a+(b-a)*t;}
inline float smoothstep(float a,float b,float x){x=saturate((x-a)/(b-a));return x*x*(3-2*x);}inline float frac(float x){return x-floorf(x);}inline float max(float a,float b){return a>b?a:b;}inline float min(float a,float b){return a<b?a:b;}inline float abs(float a){return fabsf(a);}
inline float step(float a,float x){return x>=a?1.f:0.f;}using std::floor;using std::cos;using std::sin;using std::sqrt;inline float dot(float3 a,float3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}static float _HD_Ayrinti=1;static float hdDerin(float x,float y);
#define HD_DERIN(x,y) hdDerin(x,y)
static float4 _Time={0,0,0,0};
#define inout_float float&
}

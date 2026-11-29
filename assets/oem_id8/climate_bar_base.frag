#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_opacity;
uniform float u_Segment;
uniform float u_alphaframe;
uniform float u_Hardness;
uniform float u_angle;
uniform float u_gapOffset;
uniform float u_t_cut2;
uniform float u_HardnessX;
uniform float u_gab_0;
uniform vec4 u_Color1;
uniform vec4 u_Color2;
float sstep(float a, float b, float m) {
float t = clamp((m - a)/(b -a),0., 1.);
return t * t * (3. - 2. * t);
}
vec4 colMix(vec4 c1, vec4 c2) {
float alpha = (c1.a + c2.a) - (c1.a * c2.a);
vec3 result = ((c1.a * c1.rgb) + (c2.a * c2.rgb) - (c1.a * c2.a * c2.rgb))/ clamp(alpha, 0.05, 1.);
return vec4(result, alpha);
}
varying float v_SizeX, v_SizeZ;
varying vec2 uv;
void main(void) {
vec4 CO1=u_Color1;
vec4 CO2=u_Color2;
CO1.rgb *= CO1.a;
CO2.rgb *= CO2.a;
vec4 smpl = texture2D(tex0, uv);
vec4 CO1_t = vec4 (CO1 * smpl.g);
CO1_t.rgb /= max(CO1_t.a, 0.05);
vec4 CO2_t = vec4 (CO2 * smpl.b);
CO2_t.rgb /= max(CO2_t.a, 0.05);
vec4 shd_gradient = colMix (CO1_t, CO2_t);
vec2 uv_tri = uv;
float triRight = sstep(1., u_Hardness -((0.5 - u_HardnessX)/clamp(v_SizeX, 0.005, 2880.)), (uv_tri.x ) + (uv_tri.y * (u_angle)));
float triLeft = sstep(1., u_Hardness -((0.5 - u_HardnessX)/clamp(v_SizeX, 0.005, 2880.)), (1. - uv_tri.x) + (uv_tri.y * (u_angle)));
float alpha = clamp(triLeft * triRight, 0.005, 1.);
shd_gradient.a *= alpha;
float finalCut_1 = sstep((u_Segment) - (u_alphaframe/2.),(u_Segment) - ((u_alphaframe + u_gapOffset)/2.),(1. - uv_tri.x + ((u_t_cut2 * u_gab_0) / (v_SizeX/300.))) -(uv_tri.y * (u_angle)));
float finalCut_2 = sstep((1.- u_Segment)- ((u_alphaframe)/2.),(1.- u_Segment)- ((u_alphaframe + u_gapOffset)/2.),(1. - (1. - uv_tri.x - ((u_t_cut2 * u_gab_0) / (v_SizeX/300.))) - (uv_tri.y * (u_angle))));
shd_gradient.a *= clamp(finalCut_1 + finalCut_2, 0.001, 1.);
gl_FragColor = shd_gradient;
gl_FragColor.a *= u_opacity;
}

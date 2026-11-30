#version 100
precision mediump float;
uniform sampler2D tex0;
uniform sampler2D tex1;
uniform float u_Opacity;
const float u_Pressed = float(0.000000); // const-optimized by shader optimizer!
uniform vec4 u_Color1;
uniform vec4 u_Color2;
uniform vec4 u_Color3;
varying vec2 uv;
varying highp vec2 vFading;
void main(void) {
vec2 fading = clamp(vFading, vec2(0.0), vec2(1.0));
float fade = fading.x * fading.y;
vec4 sample = texture2D(tex0, uv);
vec4 sample1 = texture2D(tex1, uv);
vec3 CO = u_Color1.rgb * sample1.b;
vec3 CO2 = u_Color2.rgb * sample1.g;
vec3 CO3 = u_Color3.rgb * sample1.r;
vec4 shd = vec4 (CO3 + CO2 + CO, sample1.b + sample1.r + sample1.g);
gl_FragColor = shd;
gl_FragColor.a *= u_Opacity * sample.a;
gl_FragColor.a *= fade;
}

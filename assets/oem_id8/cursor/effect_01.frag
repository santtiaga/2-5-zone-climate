#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_Opacity;
const float u_Selected = float(0.000000); // const-optimized by shader optimizer!
uniform vec4 u_Color1;
uniform vec4 u_Color2;
varying vec2 uv;
varying highp vec2 vFading;
void main(void) {
vec2 fading = clamp(vFading, vec2(0.0), vec2(1.0));
float fade = fading.x * fading.y;
vec4 sample = texture2D(tex0, uv);
vec3 base = ( u_Color1.rgb * sample.r );
vec3 mid = ( u_Color2.rgb * sample.b );
vec4 shd = vec4(u_Color1.rgb,sample.r);
gl_FragColor = shd;
gl_FragColor.a *= u_Opacity;
gl_FragColor.a *= fade;
}

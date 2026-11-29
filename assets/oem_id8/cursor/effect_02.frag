#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_Opacity;
const float u_Pressed = float(0.000000); // const-optimized by shader optimizer!
uniform vec4 u_Color1;
uniform vec4 u_Color2;
varying vec2 uv;
varying highp vec2 vFading;
void main(void) {
vec2 fading = clamp(vFading, vec2(0.0), vec2(1.0));
float fade = fading.x * fading.y;
vec4 sample = texture2D(tex0, uv);
vec3 shdCO = mix(u_Color1.rgb,u_Color2.rgb,sample.g);
vec4 shd = vec4(shdCO,sample.b);
gl_FragColor = shd;
gl_FragColor.a *= u_Opacity;
gl_FragColor.a *= fade;
}

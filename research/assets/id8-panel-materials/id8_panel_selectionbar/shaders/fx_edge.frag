#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_Opacity;
uniform vec4 u_Color;
uniform vec4 u_Color2;
uniform vec4 u_Color3;
varying vec2 uv;
void main(void) {
	vec4 smpl = texture2D(tex0, uv);
	vec3 CO = u_Color.rgb * smpl.b;
	vec3 CO2 = u_Color2.rgb * smpl.g;
	vec3 CO3 = u_Color3.rgb * smpl.r;
	vec4 shd = vec4(CO+CO2+CO3, 1.);
	gl_FragColor = shd;
	gl_FragColor.a *= u_Opacity;
}

#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_Opacity;
uniform vec4 u_Color;
varying vec2 uv;
void main(void) {
	vec4 smpl = texture2D(tex0, uv);
	vec4 shd = vec4(u_Color.rgb,smpl.r);
	gl_FragColor = shd;
	gl_FragColor.a *= u_Opacity;
}

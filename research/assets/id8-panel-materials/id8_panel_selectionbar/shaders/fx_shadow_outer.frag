#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_Opacity;
uniform vec4 u_Color;
varying vec2 uv;
void main(void) {
	vec4 smpl = texture2D(tex0, uv);
	vec4 CO = vec4(u_Color.rgb, smpl.g);
	gl_FragColor = CO;
	gl_FragColor.a *= u_Opacity;
}

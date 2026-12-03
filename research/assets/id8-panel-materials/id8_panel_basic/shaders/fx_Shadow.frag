#version 100
precision mediump float;
uniform sampler2D t;
uniform float opacity;
uniform float u_right;
uniform float u_left;
uniform vec4 u_Color;
varying vec2 uv;
void main(void) {
	vec4 smpl = texture2D(t,uv);
	gl_FragColor = vec4 (u_Color.rgb,(smpl.g*u_left) + (smpl.r*u_right));
	gl_FragColor.a *= opacity;
}

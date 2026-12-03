#version 100
precision mediump float;
uniform sampler2D t;
uniform float opacity;
uniform vec4 u_Color;
varying vec2 uv;
void main(void) {
	vec4 smpl = texture2D(t,uv);
	gl_FragColor = vec4 (u_Color.rgb,smpl.g);
	gl_FragColor.a *= opacity;
}

#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_opacity;
uniform float u_left;
uniform float u_right;
uniform vec4 u_color;
varying float leftEar, rightEar;
varying vec2 uv;
void main(void) {
	vec4 sample = texture2D(tex0, uv);
	vec4 shd = vec4(u_color.rgb, (sample.r*leftEar*u_left)+(sample.g*rightEar*u_right));
	gl_FragColor = shd;
	gl_FragColor.a *= u_opacity;
}

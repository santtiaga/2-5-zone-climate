#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_opacity;
uniform vec4 u_color;
varying vec2 uv;
void main(void) {
	vec4 sample = texture2D(tex0, uv);
	vec4 shd = vec4(u_color.rgb, sample.r);
	gl_FragColor = shd;
	gl_FragColor.a *= 0.925;
	gl_FragColor.a *= u_opacity;
}

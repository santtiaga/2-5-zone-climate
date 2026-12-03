#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_Opacity;
uniform vec4 u_Color;
uniform vec4 u_Color1;
varying vec2 uv;
void main(void) {
	vec4 smpl = texture2D(tex0,uv);
	vec3 mc = mix(u_Color.rgb, u_Color1.rgb,smpl.g)+(smpl.r*0.6);
	gl_FragColor = vec4(mc, 1.);
	gl_FragColor.a *= u_Opacity;
}

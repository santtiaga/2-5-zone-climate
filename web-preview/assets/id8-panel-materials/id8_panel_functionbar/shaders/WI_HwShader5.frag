#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_Opacity;
uniform float u_OpacitySecEdge;
uniform vec4 u_Color;
uniform vec4 u_Color1;
varying vec2 uv;
varying float firstEdge1, firstEdge2, secEdge;
varying float ID;
void main(void) {
	vec4 smpl = texture2D(tex0,uv);
	float alpha = firstEdge1 + firstEdge2 + (secEdge * u_OpacitySecEdge);
	vec3 mc = mix(u_Color.rgb, u_Color1.rgb,smpl.g)+(smpl.r*0.6);
	gl_FragColor = vec4(mc, 1.);
	gl_FragColor.a *= u_Opacity;
	gl_FragColor.a *= ID + u_OpacitySecEdge;
}

#version 100
precision mediump float;
uniform sampler2D tex0;
uniform sampler2D texNoise;
uniform float u_Opacity;
uniform float u_NavigationTransparency;
uniform float correctionSteps;
uniform highp float gamma;
varying vec2 uv;
varying vec2 uvNoise;
varying vec3 ca, cb, cc;
varying float v_NavigationTransparency;
void main(void) {
	vec4 smpl = texture2D(tex0, uv);
	vec3 base = ca * smpl.g;
	vec3 high = cb * smpl.b;
	vec3 mid = cc * smpl.r;
	gl_FragColor = vec4( base + high + mid, 1. );
	gl_FragColor.a *= u_Opacity;
	gl_FragColor.a *= 1. - (v_NavigationTransparency * u_NavigationTransparency);
	gl_FragColor.rgb += ( texture2D( texNoise, uvNoise ) - .5 ).rgb * (correctionSteps/255.);
}

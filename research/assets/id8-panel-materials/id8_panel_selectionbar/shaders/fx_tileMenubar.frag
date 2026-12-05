#version 100
precision mediump float;
uniform sampler2D tex0;
uniform sampler2D texNoise;
uniform float u_Opacity;
uniform float u_NavigationTransparency;
uniform float correctionSteps;
const highp float gamma = float(2.200000); // const-optimized by shader optimizer!
varying vec2 uv;
varying vec2 uvNoise;
varying vec3 ca, cb, cc;
varying float v_NavigationTransparency;
void main(void) {
	vec4 smpl = texture2D(tex0, uv);
	vec4 colormix = mix(vec4(cb.rgb, 1.), vec4(ca.rgb, 1.), smpl.g);
	vec4 shd = mix(colormix, vec4(cc.rgb, 1.), smpl.r);
	gl_FragColor = shd;
	gl_FragColor.a *= u_Opacity * smpl.a;
	gl_FragColor.a *= 1. - (v_NavigationTransparency * u_NavigationTransparency);
	gl_FragColor.rgb += ( texture2D( texNoise, uvNoise ) - .5 ).rgb * (correctionSteps/255.);
}

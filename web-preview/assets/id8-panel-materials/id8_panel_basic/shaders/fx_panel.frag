#version 100
precision mediump float;
uniform sampler2D tex0;
uniform sampler2D texNoise;
uniform float u_Opacity;
uniform float u_ContainerActive;
uniform float u_NavigationsTransparency;
const float correctionSteps = float(2.118067); // const-optimized by shader optimizer!
const highp float gamma = float(2.200000); // const-optimized by shader optimizer!
varying vec2 uv;
varying float v_NavigationTransparency;
varying vec2 uvNoise;
varying vec3 ca, cb, cc;
void main(void) {
	vec4 smpl = texture2D(tex0, uv);
	vec3 base = (ca * smpl.g);
	vec3 mid = (mix(ca, cb, u_ContainerActive) * smpl.r);
	vec3 high = (mix(ca, cc, u_ContainerActive) * smpl.b);
	vec4 shd = vec4 ((base + mid + high), smpl.r + smpl.g + smpl.b);
	gl_FragColor = shd;
	gl_FragColor.a *= u_Opacity ;
	gl_FragColor.a *= 1. - (v_NavigationTransparency * u_NavigationsTransparency);
	gl_FragColor.rgb += ( texture2D( texNoise, uvNoise ) - .5 ).rgb * (correctionSteps/255.);
	gl_FragColor.rgb = pow( gl_FragColor.rgb, vec3( gamma ) );
}

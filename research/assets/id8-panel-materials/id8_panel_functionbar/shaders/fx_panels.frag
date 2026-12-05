#version 100
precision mediump float;
uniform sampler2D tex0;
uniform sampler2D tex1;
uniform float u_opaSecPanel;
uniform float u_opacity;
const float correctionSteps = float(2.118000); // const-optimized by shader optimizer!
const highp float gamma = float(2.200000); // const-optimized by shader optimizer!
uniform float u_NavigationsTransparency;
varying vec2 uv, uv1, uv2, uv3;
varying vec3 ca, coMid, coHigh;
varying float v_NavigationTransparency, v_NavigationTransparency2;
float rand(vec2 co){
    return fract(sin(dot(co.xy ,vec2(12.9898,78.233))) * 43758.5453);
}
void main(void) {
	vec4 smpl1 = texture2D(tex0, uv);
	vec4 smpl2 = texture2D(tex1, uv1);
	vec3 base1 = (ca * smpl1.g);
	vec3 mid1 = (coMid * smpl1.r);
	vec3 high1 = (coHigh * smpl1.b);
	vec3 base2 = (ca * smpl2.g);
	vec3 mid2 = (coMid * smpl2.r);
	vec3 high2 = (coHigh * smpl2.b);
	float ID = step(0.5, uv3.x);
	float IDMix = mix(u_opaSecPanel, 1., ID);
	float z = step(0.5, uv2.x);
	vec4 shd1 = vec4(base1 + mid1 + high1, smpl1.r + smpl1.g + smpl1.b);
	vec4 shd2 = vec4(base2 + mid2 + high2, smpl2.r + smpl2.g + smpl2.b);
	vec4 shd_f = mix(shd2, shd1, z);
	gl_FragColor = shd_f;
	gl_FragColor.a *= u_opacity;
	gl_FragColor.a *= IDMix;
	gl_FragColor.a *= 1. - (v_NavigationTransparency * (u_NavigationsTransparency)) * 1.;
	gl_FragColor.a *= 1. - (v_NavigationTransparency2 * -0.075);
	gl_FragColor.rgb += vec3(rand(uv2)) * (correctionSteps/255.);
	gl_FragColor.rgb = pow( gl_FragColor.rgb, vec3( gamma ) );
}

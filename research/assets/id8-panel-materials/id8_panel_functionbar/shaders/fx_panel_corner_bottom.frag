#version 100
precision mediump float;
uniform sampler2D tex0;
uniform sampler2D texNavigation;
uniform float u_Opacity;
const float u_ContainerActive = float(0.000000); // const-optimized by shader optimizer!
uniform float u_NavigationsTransparency;
uniform float u_NavigationsTransparency2;
uniform float u_NavigationOpacity;
uniform float u_NavigationTexture;
uniform vec4 u_Color;
uniform vec4 u_Color1;
varying vec2 uv;
varying float ant, cutright, cutright2;
varying float v_NavigationTransparency, v_NavigationTransparency2;
void main(void) {
	vec4 smpl = mix(texture2D(tex0, uv), texture2D(texNavigation, uv), u_NavigationTexture);
	vec3 base = mix( u_Color.rgb, u_Color1.rgb, smpl.g );
	gl_FragColor = vec4(base, (smpl.r + smpl.g));
	gl_FragColor.a *= u_Opacity;
	gl_FragColor.a *= clamp(cutright,0., 1.);
	gl_FragColor.a *= clamp(cutright2, 0., 1.);
	gl_FragColor.a *= 0.75;
	gl_FragColor.a *= 1. - ant;
}

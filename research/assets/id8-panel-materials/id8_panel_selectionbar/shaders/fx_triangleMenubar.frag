#version 100
precision mediump float;
uniform sampler2D tex0;
uniform sampler2D tex1;
uniform float u_Opacity;
uniform float u_Menubar;
uniform vec4 u_Color;
uniform vec4 u_Color2;
varying vec2 uv;
varying float ant, cutright;
varying float v_NavigationTransparency, v_Menubar;
void main(void) {
	vec4 smpl = texture2D(tex0, uv);
	vec4 smpl2 = texture2D(tex1, uv);
	vec3 CO = u_Color.rgb * smpl.r;
	vec3 CO2 = u_Color2.rgb * smpl.b;
	vec4 shd = vec4(CO + CO2, smpl2.g);
	shd.a *= clamp(v_NavigationTransparency, 0., 1.);
	gl_FragColor = shd;
	gl_FragColor.a *= clamp(cutright,0.,1.);
	gl_FragColor.a *= u_Opacity;
	gl_FragColor.a *= 1. - ant;
}

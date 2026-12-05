#version 100
precision mediump float;
uniform sampler2D texture;
uniform vec4 u_Color1;
uniform float u_Opacity;
uniform float u_NavigationTransparency;
varying vec2 uv;
void main(void) {
	vec4 smpl = texture2D(texture,uv);
	vec4 shd = vec4 (u_Color1.rgb, smpl.g);
	gl_FragColor = shd;
	gl_FragColor.a *= u_Opacity - u_NavigationTransparency;
}

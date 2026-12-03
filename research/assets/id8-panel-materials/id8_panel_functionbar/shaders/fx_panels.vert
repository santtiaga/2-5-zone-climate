#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec2 a_TextureCoordinate1;
attribute vec2 a_TextureCoordinate2;
attribute vec2 a_TextureCoordinate3;
attribute vec3 a_Position;
attribute vec4 a_Color;
attribute vec4 a_Color_1;
uniform mat4 u_MVPMatrix;
uniform float u_sizeX1;
uniform float u_sizeX2;
uniform float u_sizeZ;
const float gamma = float(2.200000); // const-optimized by shader optimizer!
uniform float u_ContainerActive;
uniform vec4 u_ColorA;
uniform vec4 u_ColorB;
uniform vec4 u_ColorC;
varying vec2 uv, uv1, uv2, uv3;
varying vec3 ca, coMid, coHigh;
varying float v_NavigationTransparency, v_NavigationTransparency2;
vec3 linearize(vec4 color) {
	return pow( color.rgb, vec3( 1./gamma));
}
void main(void) {
	uv = a_TextureCoordinate;
	uv1 = a_TextureCoordinate1;
	uv2 = a_TextureCoordinate2;
	uv3 = a_TextureCoordinate3;
	ca = linearize(u_ColorA);
	vec3 cb = linearize( u_ColorB);
	vec3 cc = linearize( u_ColorC);
	coMid = mix(ca, cb, u_ContainerActive);
	coHigh = mix(ca, cc, u_ContainerActive);
	vec3 p = a_Position;
	p.x += (u_sizeX1 - 1.) * a_Color.b;
	p.z += (u_sizeZ-1.) * a_Color.g;
	p.x += u_sizeX2 * a_Color.r;
	gl_Position = u_MVPMatrix * vec4(p, 1.);
	v_NavigationTransparency = a_Color_1.r;
	v_NavigationTransparency2 = a_Color_1.g;
}

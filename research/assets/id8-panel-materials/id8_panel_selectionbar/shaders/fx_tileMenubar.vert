#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform float u_SizeX;
uniform float u_SizeZ;
uniform float noiseSize;
uniform mat4 u_MVPMatrix;
uniform vec4 u_ColorA;
uniform vec4 u_ColorB;
uniform vec4 u_ColorC;
uniform vec4 u_resolution;
const float gamma = float(2.200000); // const-optimized by shader optimizer!
varying vec2 uv;
varying vec2 uvNoise;
varying vec3 ca, cb, cc;
varying float v_NavigationTransparency;
vec3 linearize( vec4 color ) {
	return color.rgb;
}
void main(void) {
	uv = a_TextureCoordinate;
	uvNoise = uv * vec2( u_SizeX, u_SizeZ ) / noiseSize;
	ca = linearize( u_ColorA );
	cb = linearize( u_ColorB );
	cc = linearize( u_ColorC );
	float growX = a_Color.b;
	float growZ = a_Color.g;
	vec3 p = a_Position;
	p.x = u_SizeX * growX;
	p.z = u_SizeZ * growZ;
	vec4 pos = vec4(p.xyz, 1.0);
	gl_Position = u_MVPMatrix * pos;
	v_NavigationTransparency = a_Color.b;
}

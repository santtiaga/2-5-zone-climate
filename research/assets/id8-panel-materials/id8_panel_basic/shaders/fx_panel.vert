#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform mat4 u_MVPMatrix;
uniform vec4 u_resolution;
uniform float u_SizeX;
uniform float u_SizeZ;
const float noiseSize = float(2.361804); // const-optimized by shader optimizer!
uniform vec4 u_ColorA;
uniform vec4 u_ColorB;
uniform vec4 u_ColorC;
const float gamma = float(2.200000); // const-optimized by shader optimizer!
varying vec2 uv;
varying float v_NavigationTransparency;
varying vec2 uvNoise;
varying vec3 ca, cb, cc;
vec3 linearize( vec4 color ) {
	return pow( color.rgb, vec3( 1./gamma ) );
}
void main(void) {
	uv = a_TextureCoordinate;
	uvNoise = uv * vec2( u_SizeX, u_SizeZ ) / noiseSize;
	ca = linearize( u_ColorA );
	cb = linearize( u_ColorB );
	cc = linearize( u_ColorC);
	vec3 p = a_Position;
	p.x += (uv.x * u_SizeX);
	p.z += (uv.y * u_SizeZ);
	gl_Position = u_MVPMatrix * vec4(p, 1.);
	v_NavigationTransparency = a_Color.g;
}

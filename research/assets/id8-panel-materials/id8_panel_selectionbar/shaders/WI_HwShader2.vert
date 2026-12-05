#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform float u_SizeX;
uniform float u_SizeZ;
uniform mat4 u_MVPMatrix;
varying vec2 uv;
void main(void) {
	uv = a_TextureCoordinate;
	float growX = a_Color.g;
	float growZ = a_Color.b;
	vec3 p = a_Position;
	p.x = 325. * growX;
	p.z = 480. * growZ;
	vec4 pos = vec4(p.xyz, 1.0);
	gl_Position = u_MVPMatrix * pos;
}

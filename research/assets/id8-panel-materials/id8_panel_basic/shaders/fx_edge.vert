#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform mat4 u_MVPMatrix;
uniform float u_SizeZ;
uniform float u_SizeX;
varying vec2 uv;
void main(void) {
	uv = a_TextureCoordinate;
	vec3 pos = a_Position;
	pos.z += ((u_SizeZ - 1.) * a_Color.g);
	pos.z += ((u_SizeZ/2.) * a_Color.r);
	pos.x += u_SizeX * a_Color.b;
	gl_Position = u_MVPMatrix * vec4(pos, 1.);
}

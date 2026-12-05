#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec2 a_TextureCoordinate1;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform mat4 u_MVPMatrix;
uniform float u_SizeZ;
uniform float u_offsetX;
varying vec2 uv;
varying float firstEdge1, firstEdge2, secEdge;
varying float ID;
void main(void) {
	ID = step(1.5 , a_TextureCoordinate1.x);
	uv = a_TextureCoordinate;
	vec3 pos = a_Position;
	pos.z += ((u_SizeZ - 1.) * a_Color.g);
	pos.z += ((u_SizeZ/2.) * a_Color.r);
	pos.x += (u_offsetX - 4.) * a_Color.b;
	gl_Position = u_MVPMatrix * vec4(pos, 1.);
}

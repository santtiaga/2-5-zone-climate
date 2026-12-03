#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform float u_SizeX;
uniform mat4 u_MVPMatrix;
varying float leftEar, rightEar;
varying vec2 uv;
void main(void) {
	uv = a_TextureCoordinate;
	vec3 pos = a_Position;
	rightEar = a_Color.r;
	leftEar = a_Color.g;
	pos.x += rightEar * u_SizeX;
	gl_Position = u_MVPMatrix * vec4(pos, 1.);
}

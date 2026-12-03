#version 100
precision highp float;
attribute vec3 a_Position;
attribute vec4 a_Color;
attribute vec2 a_TextureCoordinate;
uniform mat4 u_MVPMatrix;
uniform float u_SizeZ;
varying vec2 uv;
void main(void) {
	uv = a_TextureCoordinate;
	vec3 pos = a_Position;
	pos.x = a_Color.g * -100.;
	pos.z = a_Color.r * u_SizeZ;
	gl_Position = u_MVPMatrix * vec4(pos, 1.);
}

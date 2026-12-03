#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec2 a_TextureCoordinate1;
attribute vec3 a_Position;
uniform mat4 u_MVPMatrix;
uniform float OffsetX;
uniform float OffsetZ;
varying vec2 uv;
void main(void) {
	uv = a_TextureCoordinate;
	vec3 pos = a_Position;
	pos.x += a_TextureCoordinate1.x * OffsetX;
	pos.z += a_TextureCoordinate1.y * OffsetZ;
	gl_Position = u_MVPMatrix * vec4(pos, 1.);
}

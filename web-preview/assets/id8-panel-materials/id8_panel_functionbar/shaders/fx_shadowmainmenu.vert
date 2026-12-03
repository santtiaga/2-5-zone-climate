#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
uniform mat4 u_MVPMatrix;
varying vec2 uv;
void main(void) {
	uv = a_TextureCoordinate;
	gl_Position = u_MVPMatrix * vec4(a_Position, 1.);
}

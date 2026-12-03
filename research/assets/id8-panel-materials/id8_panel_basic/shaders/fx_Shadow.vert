#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec2 a_TextureCoordinate1;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform mat4 u_MVPMatrix;
uniform float OffsetX;
uniform float OffsetZ;
uniform float u_ShadowWidth;
varying vec2 uv;
void main(void) {
	uv = a_TextureCoordinate;
	float rightShadow = a_Color.r;
	float growRight = a_Color.g;
	float growLeft = a_Color.b;
	vec3 pos = a_Position;
	pos.z += a_TextureCoordinate1.y * OffsetZ;
	pos.x += rightShadow * (OffsetX);
	pos.x += (growRight * (u_ShadowWidth - 1.)) - 1.;
	pos.x -= (growLeft * (u_ShadowWidth - 1.)) -1.;
	gl_Position = u_MVPMatrix * vec4(pos, 1.);
}

#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform mat4 u_MVPMatrix;
uniform float u_SizeX;
uniform float u_SizeZ;
varying float v_SizeX, v_SizeZ;
varying vec2 uv;
void main(void) {
uv = a_TextureCoordinate;
float growX = a_Color.r;
float growX2 = a_Color.b;
float growZ = a_Color.g;
vec3 p = a_Position;
p.x += growX * (u_SizeX + 5.5);
p.x -= growX2 * (u_SizeX + 5.5);
p.z += (u_SizeZ - 1.) * growZ;
v_SizeX = u_SizeX;
v_SizeZ = u_SizeZ;
gl_Position = u_MVPMatrix * vec4(p, 1.);
}

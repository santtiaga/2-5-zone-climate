#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec2 a_TextureCoordinate1;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform mat4 u_MVPMatrix;
uniform float u_SizeX;
uniform float u_SizeZ;
varying vec2 uv, uv2;
varying float v_lineHeighttop, v_lineHeightbottom, v_lineAbstandbottom;
void main(void) {
    uv = a_TextureCoordinate;
    uv2 = a_TextureCoordinate1;
    float GrowX = a_Color.r;
    float GrowZ = a_Color.b;
    vec3 p = a_Position;
    p.x += GrowX * (u_SizeX - 1.);
    p.z += GrowZ * (u_SizeZ - 1.);
    v_lineHeighttop = 1. / clamp(u_SizeZ, 0.005, 2880.);
    v_lineHeightbottom = 1. / clamp(u_SizeZ, 0.005, 2880.);
    v_lineAbstandbottom = 1. - (1. / clamp(u_SizeZ, 0.005, 2880.));
    gl_Position = u_MVPMatrix * vec4(p, 1.);
}

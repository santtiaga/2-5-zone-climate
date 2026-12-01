#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec2 a_TextureCoordinate1;
attribute vec3 a_Position;
uniform mat4 u_MVPMatrix;
uniform float u_SizeX;
uniform float u_SizeZ;
uniform float u_noSegments;
varying float v_SizeX, v_SizeZ, v_cutZ;
varying vec2 v_uv, v_uv1;
void main(void) {
    v_uv = a_TextureCoordinate;
    v_uv1 = a_TextureCoordinate1;
    vec3 p = a_Position;
    p.x *= u_SizeX + (2. * u_noSegments);
    p.z *= u_SizeX;
    v_SizeX = u_SizeX;
    v_SizeZ = u_SizeZ;
    v_cutZ = ((u_SizeZ / u_SizeX) - v_uv.y) * 10000.;
    gl_Position = u_MVPMatrix * vec4(p, 1.);
}

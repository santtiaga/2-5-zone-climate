#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform mat4 u_MVPMatrix;
uniform float u_Angle;
uniform float u_SectionLeft;
uniform float u_SectionRight;
varying vec2 v_uv;
void main(void) {
    v_uv = a_TextureCoordinate;
    vec4 p = vec4(a_Position, 1.);
    p.x += a_Color.b * u_Angle;
    p.x += a_Color.r * u_SectionLeft;
    p.x -= a_Color.g * u_SectionRight;
    gl_Position = u_MVPMatrix * p;
}

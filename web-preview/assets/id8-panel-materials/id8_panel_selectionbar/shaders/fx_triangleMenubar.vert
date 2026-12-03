#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
attribute vec4 a_Color;
uniform mat4 u_MVPMatrix;
uniform vec4 u_resolution;
uniform float u_SizeX;
uniform float u_SizeZ;
uniform float u_cutright;
uniform float u_CornerSizeZ;
uniform float u_NavigationTransparency;
varying vec2 uv;
varying float ant, cutright;
varying float v_NavigationTransparency, v_Menubar;
void main(void) {
	uv = a_TextureCoordinate;
	vec3 pos = a_Position;
	pos.z += (u_SizeZ - 1.) * a_Color.g;
	float AngleRatio = 275./300.;
	pos.x += u_SizeX*AngleRatio * a_Color.r;
	ant = a_Color.b;
	gl_Position = u_MVPMatrix * vec4(pos, 1.);
	cutright = 1. - (uv.x - (u_cutright - 2.)/u_CornerSizeZ/2.)*2000.;
	v_Menubar = a_Color.g;
	v_NavigationTransparency = 1. - (u_NavigationTransparency - uv.x);
}

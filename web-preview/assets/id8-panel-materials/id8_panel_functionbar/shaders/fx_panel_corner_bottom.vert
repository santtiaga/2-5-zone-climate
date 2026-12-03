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
uniform float u_cutrightX;
uniform float u_cutrightZ;
uniform float u_CornerSizeZ;
varying vec2 uv;
varying float ant, cutright, cutright2;
varying float v_NavigationTransparency, v_NavigationTransparency2;
void main(void) {
	uv = a_TextureCoordinate;
	vec3 pos = a_Position;
	pos.z += (u_SizeZ - 1.) * a_Color.g;
	float AngleRatio = 274./300.;
	pos.x += (u_SizeX - 1.)* AngleRatio * a_Color.r;
	ant = a_Color.b;
	gl_Position = u_MVPMatrix * vec4(pos, 1.);
	cutright = 1. - (uv.x - (u_cutrightX/(u_CornerSizeZ + 3.)))*1000.;
	cutright2 = 1. - (uv.y - u_cutrightZ/(u_SizeZ + 1. )) * 1000.;
	v_NavigationTransparency = a_Color.g;
	v_NavigationTransparency2 = a_Color.r;
}

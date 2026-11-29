#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
uniform mat4 u_MVPMatrix;
const float u_SizeX = float(0.000000); // const-optimized by shader optimizer!
const float u_SizeZ = float(0.000000); // const-optimized by shader optimizer!
const float u_Width = float(0.000000); // const-optimized by shader optimizer!
varying vec2 uv;
uniform highp mat4 u_MMatrix;
uniform highp vec4 u_ScrollAreaFadeParameters;
uniform highp mat4 u_ScrollAreaInverseWorldTransformation;
uniform highp float u_ScrollAreaDirection;
varying vec2 vFading;
vec2 calcMask( vec2 posXZ ) {
vec2 result = vec2(1.,1.);
if (u_ScrollAreaDirection < 0.0) {
result.x = (posXZ.y - u_ScrollAreaFadeParameters.x) * u_ScrollAreaFadeParameters.y;
result.y = 1.0 - ((posXZ.y - u_ScrollAreaFadeParameters.z) * u_ScrollAreaFadeParameters.w);
}
else if (u_ScrollAreaDirection > 0.0) {
result.x = (posXZ.x - u_ScrollAreaFadeParameters.x) * u_ScrollAreaFadeParameters.y;
result.y = 1.0 - ((posXZ.x - u_ScrollAreaFadeParameters.z) * u_ScrollAreaFadeParameters.w);
}
return result;
}
void main(void) {
uv = a_TextureCoordinate;
vec4 p = vec4(a_Position, 1.);
vec4 scrollAreaPos = u_ScrollAreaInverseWorldTransformation * u_MMatrix * p;
vFading = calcMask( scrollAreaPos.xz );
gl_Position = u_MVPMatrix * p;
}

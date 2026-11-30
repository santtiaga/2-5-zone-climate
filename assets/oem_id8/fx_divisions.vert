#version 100
precision highp float;
attribute vec2 a_TextureCoordinate;
attribute vec3 a_Position;
uniform mat4 u_MVPMatrix;
uniform float u_progress;
uniform float u_segments;
uniform float u_Scale;
varying vec2 uv, uvB;
varying float fade1, v_divisions, v_scale;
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
    mat4 composeMatrix = u_ScrollAreaInverseWorldTransformation;
    uv = a_TextureCoordinate;
    uvB = a_TextureCoordinate;
    uvB.x *= u_segments;
    uv.y += mix(-2., 0.,u_Scale);
    vec4 pos = vec4(a_Position.xyz, 1.0);
    vec4 scrollAreaPos = composeMatrix * u_MMatrix * pos;
    vFading = calcMask( scrollAreaPos.xz );
    gl_Position = u_MVPMatrix * pos;
    fade1 = 1. - (uv.x - mix(0.,1.,u_progress)) *500.;
    v_divisions = u_segments;
    v_scale = u_Scale;
}
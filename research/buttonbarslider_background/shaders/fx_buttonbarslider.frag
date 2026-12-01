#version 100
precision mediump float;
uniform float u_opacity;
uniform float u_iseditmode;
uniform vec4 u_Color;
uniform vec4 u_Color2;
uniform vec4 u_Color3;
uniform vec4 u_Color4;
uniform vec4 u_Color5;
uniform vec4 u_Color6;
uniform vec4 u_Color7;
uniform vec4 u_Color8;
uniform vec4 u_Color9;
uniform vec4 u_Color11;
varying vec2 uv, uv2;
varying float v_lineHeighttop, v_lineHeightbottom, v_lineAbstandbottom;
float ramp(float t, float bias) {
    return mix(t, t * t, -bias);
}
vec4 colMix(vec4 c1, vec4 c2) {
    float alpha = (c1.a + c2.a) - (c1.a * c2.a);
    vec3 result = ((c1.a * c1.rgb) + (c2.a * c2.rgb) -
                   (c1.a * c2.a * c2.rgb)) / clamp(alpha, 0.005, 1.);
    return vec4(result, alpha);
}
float sstep(float a, float b, float m) {
    float t = clamp((m - a) / (b - a), 0., 1.);
    return t * t * (3. - 2. * t);
}
float rand(vec2 co) {
    return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
}
void main(void) {
    vec2 uvMirror = vec2(abs(uv.x), uv.y);
    float gradient_01 = sstep(-0.075, 1.1, uv.y);
    vec4 idle = mix(u_Color, u_Color2, gradient_01);

    float t2 = clamp((uv2.x - 0.) / (0.5 - 0.), 0., 1.);
    float t3 = clamp((uv2.x - 0.5) / (1. - 0.5), 0., 1.);
    vec4 topline = mix(u_Color3, u_Color4, ramp(t2, 0.5));
    topline = mix(topline, u_Color3, ramp(t3, -0.5));
    topline.a *= 0.4;
    float lineheighttop = 1. - (step(uv2.y, 0.) +
                            step(1. - uv2.y, 1. - 0. - v_lineHeighttop));
    float linelenghttop = 1. - (step(uv2.x, 0.) + step(1. - uv2.x, 0.));
    topline.a *= lineheighttop * linelenghttop;

    float t4 = clamp((uv2.x - 0.05) / (0.5 - 0.05), 0., 1.);
    float t5 = clamp((uv2.x - 0.55) / (1. - 0.55), 0., 1.);
    vec4 bottomline = mix(u_Color5, u_Color6, ramp(t4, 0.));
    bottomline = mix(bottomline, u_Color5, ramp(t5, 0.));
    float lineheightbottom = 1. - (step(uv2.y, v_lineAbstandbottom) +
                               step(1. - uv2.y, 1. - v_lineAbstandbottom - v_lineHeightbottom));
    float linelenghtbottom = 1. - (step(uv2.x, 0.) + step(1. - uv2.x, 0.));
    bottomline.a *= lineheightbottom * linelenghtbottom;

    float t11 = clamp((uvMirror.x - 0.475) / (0.8 - 0.325), 0., 1.);
    float t12 = clamp((uvMirror.x - 0.8) / (0.99 - 0.8), 0., 1.);
    vec4 CO7 = u_Color7.rgba;
    CO7.rgb *= CO7.a;
    vec4 CO8 = u_Color8.rgba;
    CO8.rgb *= CO8.a;
    vec4 CO9 = u_Color9.rgba;
    CO9.rgb *= CO9.a;
    vec4 editmode = mix(CO9, CO8, ramp(t11, -0.55));
    editmode = mix(editmode, CO7, ramp(t12, -0.4));
    editmode.rgb /= max(editmode.a, 0.05);
    float gradient_02 = sstep(0.475, 1., uv.x);
    float gradient_03 = sstep(-1., -0.475, uv.x);
    editmode.a *= gradient_02;
    editmode.a += 1. - gradient_03;
    editmode.a *= u_iseditmode;

    vec4 shd = colMix(topline, idle);
    shd = colMix(shd, bottomline);
    shd = colMix(editmode, shd);
    gl_FragColor = shd;
    gl_FragColor.a *= u_opacity;
    gl_FragColor.rgb += vec3(rand(uv)) * 0.006;
}

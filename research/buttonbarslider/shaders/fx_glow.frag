#version 100
precision mediump float;
uniform sampler2D texture;
uniform vec4 u_Color;
uniform float u_Opacity;
uniform float u_Progress;
uniform float u_ToggleProgress;
uniform float u_ToggleDisabled;
varying vec2 v_uv;
float sstep(float a, float b, float m) {
    float t = clamp((m - a) / (b - a), 0., 1.);
    return t * t * (3. - 2. * t);
}
void main(void) {
    float smpl = texture2D(texture, v_uv).r;
    vec4 shd = vec4(u_Color.rgb, u_Color.a * smpl);
    vec4 shd_disabled;
    shd.a *= 1. - sstep(u_Progress, u_Progress + 0.025, v_uv.x);
    shd.a *= u_ToggleProgress;
    vec4 shd_final = mix(shd_disabled, shd, u_ToggleDisabled);
    gl_FragColor = shd_final;
    gl_FragColor.a *= u_Opacity;
}

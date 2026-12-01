#version 100
precision mediump float;
uniform float u_Opacity;
uniform float u_ToggleDisabled;
uniform float u_Hardness;
uniform float u_Offset_left;
uniform float u_Offset_right;
uniform float u_Progress;
uniform float u_ToggleProgress;
uniform vec4 u_Color_01;
uniform vec4 u_Color_02;
varying float v_SizeX, v_SizeZ, v_cutZ;
varying vec2 v_uv, v_uv1;
float sstep(float a, float b, float m) {
    float t = clamp((m - a) / (b - a), 0., 1.);
    return t * t * (3. - 2. * t);
}
vec2 rotate(vec2 p, float rad) {
    float s = sin(rad);
    float c = cos(rad);
    return vec2(c * p.x - s * p.y, s * p.x + c * p.y);
}
vec4 colMix(vec4 c1, vec4 c2) {
    float alpha = (c1.a + c2.a) - (c1.a * c2.a);
    vec3 result = ((c1.a * c1.rgb) + (c2.a * c2.rgb) -
                   (c1.a * c2.a * c2.rgb)) / clamp(alpha, 0.05, 1.);
    return vec4(result, alpha);
}
void main(void) {
    vec2 uv_Triangle = v_uv;
    uv_Triangle.y -= v_SizeZ / v_SizeX;
    uv_Triangle.y *= -0.775;
    uv_Triangle.x *= 1.;
    uv_Triangle.x += 1. / v_SizeX;
    float triangle_left = sstep(1., u_Hardness,
                                ((1. - uv_Triangle.x) + uv_Triangle.y));
    float triangle_right = sstep(1., u_Hardness,
                                 ((uv_Triangle.x) + uv_Triangle.y));
    vec4 shd_disabled = u_Color_01;
    shd_disabled.a *= triangle_left * triangle_right;

    vec2 uv_Segments = v_uv;
    float uv_Angle = rotate(uv_Segments, 0.55).x;
    float seg_01 = 1. - (sstep(0.1505 + u_Offset_left, 0.1545 + u_Offset_right, uv_Angle) -
                         sstep(0.1705 - u_Offset_right, 0.1745 - u_Offset_left, uv_Angle));
    float seg_02 = 1. - (sstep(0.32285 + u_Offset_left, 0.32685 + u_Offset_right, uv_Angle) -
                         sstep(0.34285 - u_Offset_right, 0.34685 - u_Offset_left, uv_Angle));
    float seg_03 = 1. - (sstep(0.4952 + u_Offset_left, 0.4992 + u_Offset_right, uv_Angle) -
                         sstep(0.5152 - u_Offset_right, 0.5192 - u_Offset_left, uv_Angle));
    float seg_04 = 1. - (sstep(0.66755 + u_Offset_left, 0.67155 + u_Offset_right, uv_Angle) -
                         sstep(0.68755 - u_Offset_right, 0.69155 - u_Offset_left, uv_Angle));
    float segmentsTotal = seg_01 * seg_02 * seg_03 * seg_04;
    vec4 shd_enabled = vec4(u_Color_01.rgb, u_Color_01.a * segmentsTotal);
    vec4 shd_progress = vec4(u_Color_02.rgb, u_Color_02.a * segmentsTotal);
    shd_progress.a *= step(v_uv1.x, u_Progress);
    shd_progress.a *= u_ToggleProgress;
    vec4 shd_final = colMix(shd_progress, shd_enabled);
    vec4 shd = mix(shd_disabled, shd_final, u_ToggleDisabled);
    gl_FragColor = shd;
    gl_FragColor.a *= clamp(v_cutZ, 0., 1.);
    gl_FragColor.a *= u_Opacity;
}

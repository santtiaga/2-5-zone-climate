#version 100
precision mediump float;
uniform sampler2D tex0;
uniform float u_Opacity;
uniform vec4 u_Color1;
varying vec2 uv, uvB;
varying float fade1, v_divisions, v_scale;
float subdivs( float div, float num ) {
    float hardness = 800./num;
    float scaleWidth = mix(0.007, 0.002, v_scale);
    float width = scaleWidth*num;
    float sep = clamp( (div - width) * hardness, 0., 1.);
    sep *= clamp( ((1.-div) - width) * hardness, 0., 1.);
    return sep;
}
varying highp vec2 vFading;
void main(void) {
    vec2 fading = clamp(vFading, vec2(0.0), vec2(1.0));
    float fade = fading.x * fading.y;
    float div = subdivs(fract(uvB.x), v_divisions);
    float sampl = texture2D(tex0, uv).r;
    vec3 base = ( u_Color1.rgb * sampl );
    vec4 shd = vec4((u_Color1.rgb),sampl);
    shd.a *= clamp(fade1, 0., 1.);
    gl_FragColor = shd;
    gl_FragColor.a *= (u_Opacity - div);
    gl_FragColor.a *= fade;
}
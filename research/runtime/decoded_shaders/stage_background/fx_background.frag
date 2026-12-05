#version 100
precision mediump float;
uniform sampler2D tex0;
uniform sampler2D tex1;
uniform sampler2D tex2;
uniform float u_Opacity;
uniform float u_ListSpot;
uniform float u_intensity;
uniform float u_home;
uniform float u_dim;
uniform vec4 u_ColorA;
uniform vec4 u_ColorB;
uniform vec4 u_ColorGlow;
uniform vec4 u_Color_Spot_A;
uniform vec4 u_Color_Spot_B;
uniform vec4 u_Color_Spot_C;
varying vec2 uv, uvHome, uvPlayerList, uvBGSpot;
varying float fade;

vec4 over(vec4 dest, vec4 source) {
    vec4 result = dest;
    result.xyz *= 1.0 - source.a;
    result.xyz += source.rgb * source.a;
    result.a += source.a;
    return result;
}

void main(void) {
    vec4 smpl = texture2D(tex0, vec2(abs(uvBGSpot.x), uvBGSpot.y));
    vec4 smplHome = texture2D(tex1, vec2(abs(uvHome.x), uvHome.y));
    vec4 smplPlayerList = texture2D(tex2, vec2(abs(uvPlayerList.x), uvPlayerList.y));

    float uvBG_Ratio = uv.y * 1.7;
    vec3 co_bg = mix(u_ColorB.rgb, u_ColorA.rgb, uvBG_Ratio);
    vec4 shd_bg_gradient = vec4(co_bg, 1.0);
    vec4 shd_bg_spot = vec4(u_ColorGlow.rgb, smpl.a);
    vec4 shd_bg = over(shd_bg_gradient, shd_bg_spot);

    vec3 co_home = mix(u_Color_Spot_B.rgb, u_Color_Spot_A.rgb, smplHome.g + smplHome.b);
    vec4 shd_home = vec4(co_home, smplHome.a * u_intensity);
    vec3 co_player_list = mix(u_Color_Spot_B.rgb, u_Color_Spot_A.rgb, smplPlayerList.g * u_ListSpot);
    vec4 shd_player_list = vec4(co_player_list, smplPlayerList.a * u_intensity);

    vec4 co = mix(shd_player_list, shd_home, u_home);
    vec4 result = over(shd_bg, co);
    vec4 shd_dim = vec4(u_ColorA.rgb, 0.45);
    vec4 result_dim = over(result, shd_dim * u_dim);

    gl_FragColor = result_dim;
    gl_FragColor.a *= u_Opacity;
    gl_FragColor.a *= clamp(fade, 0.0, 1.0);
}

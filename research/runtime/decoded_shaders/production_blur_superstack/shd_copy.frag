#version 300 es
precision mediump float;
precision mediump int;
uniform sampler2D tex0;
in highp vec2 uvCoord;
out vec4 fragmentColor;
void main(void)
{
  vec2 delta = 1.0 / vec2(textureSize(tex0, 0));
  vec4 color;
  color  = texture(tex0, uvCoord + delta * vec2( 1.0,  1.0)) * 0.25;
  color += texture(tex0, uvCoord + delta * vec2(-1.0,  1.0)) * 0.25;
  color += texture(tex0, uvCoord + delta * vec2(-1.0, -1.0)) * 0.25;
  color += texture(tex0, uvCoord + delta * vec2( 1.0, -1.0)) * 0.25;
  fragmentColor = vec4(color.rgb * color.a, 1.0);
}

#version 300 es
precision mediump float;
precision mediump int;
const int kernelSize = 3;
const float offset[kernelSize] = float[](0.0, 1.3846153846, 3.2307692308);
const float weight[kernelSize] = float[](0.2270270270, 0.3162162162, 0.0702702703);
uniform sampler2D tex0;
in highp vec2 uvCoord;
out vec4 fragmentColor;
void main(void)
{
  float delta_x = 1.0 / float(textureSize(tex0, 0).x);
  vec3 color = texture(tex0, uvCoord).rgb * weight[0];
  for (int i = 1; i < kernelSize; i++) {
    color += texture(tex0, vec2(uvCoord.x + delta_x * offset[i], uvCoord.y)).rgb * weight[i];
    color += texture(tex0, vec2(uvCoord.x - delta_x * offset[i], uvCoord.y)).rgb * weight[i];
  }
  fragmentColor = vec4(color, 1.0);
}

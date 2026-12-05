#version 300 es
precision mediump float;
precision mediump int;
const int kernelSize = 6; // 3.0
const float kernel[] = float[kernelSize](0.1424, 0.1346, 0.1139, 0.0863, 0.0585, 0.0355);
uniform float u_strength;
uniform sampler2D tex0;
in highp vec2 uvCoord;
out vec3 fragmentColor;
void main(void)
{
  float delta_y = 1.0 / float(textureSize(tex0, 0).y);
  vec3 color = vec3(0.0);
  for (int i = 1; i < kernelSize; i++) {
    color += texture(tex0, vec2(uvCoord.x, uvCoord.y + delta_y * float(i))).rgb * kernel[i];
    color += texture(tex0, vec2(uvCoord.x, uvCoord.y - delta_y * float(i))).rgb * kernel[i];
  }
  color *= u_strength;
  color += texture(tex0, uvCoord).rgb * (1.0 - (1.0 - kernel[0]) * u_strength);
  fragmentColor = color;
}

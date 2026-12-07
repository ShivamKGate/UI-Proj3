/**
 * lighting uses ambient + directional N dot L
 * and Blinn-Phong specular H = normalize(L+V)
 */

export const bubbleVertexSource = `
  attribute vec3 aPosition;
  attribute vec3 aNormal;

  uniform mat4 uModel;
  uniform mat4 uView;
  uniform mat4 uProjection;

  varying vec3 vNormal;
  varying vec3 vWorldPos;

  void main() {
    vec4 world = uModel * vec4(aPosition, 1.0);
    vWorldPos = world.xyz;
    vNormal = normalize(mat3(uModel) * aNormal);
    gl_Position = uProjection * uView * world;
  }
`

export const bubbleFragmentSource = `
  precision mediump float;

  uniform vec3 uCameraPos;
  uniform vec3 uBaseColor;
  uniform float uAlpha;
  uniform vec3 uAmbient;
  uniform vec3 uDirLightDir;
  uniform vec3 uDirLightColor;
  uniform float uShininess;
  uniform float uSpecularScale;

  varying vec3 vNormal;
  varying vec3 vWorldPos;

  void main() {
    vec3 N = normalize(vNormal);
    vec3 V = normalize(uCameraPos - vWorldPos);
    vec3 L = normalize(uDirLightDir);

    float NdotL = max(dot(N, L), 0.0);
    vec3 diffuse = uBaseColor * uDirLightColor * NdotL;

    vec3 specular = vec3(0.0);
    if (NdotL > 0.0) {
      vec3 H = normalize(L + V);
      specular = vec3(0.9, 0.95, 1.0) * uSpecularScale * pow(max(dot(N, H), 0.0), uShininess);
    }

    vec3 color = uBaseColor * uAmbient + diffuse + specular;
    float alpha = clamp(uAlpha + specular.r * 0.25, 0.1, 0.75);
    gl_FragColor = vec4(color, alpha);
  }
`

export const starVertexSource = `
  attribute vec3 aPosition;
  attribute float aSize;

  uniform mat4 uView;
  uniform mat4 uProjection;

  varying float vBright;

  void main() {
    vBright = aSize;
    gl_Position = uProjection * uView * vec4(aPosition, 1.0);
    gl_PointSize = mix(1.0, 2.8, aSize);
  }
`

export const starFragmentSource = `
  precision mediump float;
  varying float vBright;

  void main() {
    vec2 p = gl_PointCoord * 2.0 - 1.0;
    float d = dot(p, p);
    if (d > 1.0) discard;
    float a = (1.0 - d) * vBright;
    gl_FragColor = vec4(0.85, 0.9, 1.0, a);
  }
`

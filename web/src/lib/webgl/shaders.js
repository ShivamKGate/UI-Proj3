/**
 * Lighting: ambient + directional diffuse (N·L) + Blinn-Phong specular.
 * Iridescence: view-angle (fresnel) + crude thin-film palette cycling between
 * purple and green bands, modulated by a slow time offset so the soap film
 * breathes.
 */

export const bubbleVertexSource = `
  attribute vec3 aPosition;
  attribute vec3 aNormal;

  uniform mat4 uModel;
  uniform mat4 uView;
  uniform mat4 uProjection;

  varying vec3 vNormal;
  varying vec3 vWorldPos;
  varying vec3 vLocalPos;

  void main() {
    vec4 world = uModel * vec4(aPosition, 1.0);
    vWorldPos = world.xyz;
    vLocalPos = aPosition;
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
  uniform float uTime;
  uniform float uIridescence;

  varying vec3 vNormal;
  varying vec3 vWorldPos;
  varying vec3 vLocalPos;

  // soap-film palette: purple → cyan → green → pink, muted so the center of
  // the bubble stays cool and only grazes look saturated.
  vec3 filmPalette(float t) {
    vec3 purple = vec3(0.55, 0.42, 0.82);
    vec3 cyan   = vec3(0.45, 0.78, 0.86);
    vec3 green  = vec3(0.48, 0.84, 0.62);
    vec3 pink   = vec3(0.88, 0.58, 0.82);
    float phase = fract(t);
    if (phase < 0.33) return mix(purple, cyan, smoothstep(0.0, 1.0, phase / 0.33));
    if (phase < 0.66) return mix(cyan, green, smoothstep(0.0, 1.0, (phase - 0.33) / 0.33));
    return mix(green, pink, smoothstep(0.0, 1.0, (phase - 0.66) / 0.34));
  }

  void main() {
    vec3 N = normalize(vNormal);
    vec3 V = normalize(uCameraPos - vWorldPos);
    vec3 L = normalize(uDirLightDir);

    float NdotL = max(dot(N, L), 0.0);
    float NdotV = max(dot(N, V), 0.0);

    // Schlick-ish fresnel: rim grows at grazing angles — the soap film look.
    float fresnel = pow(1.0 - NdotV, 2.0);

    // Thin-film interference depends on the optical path 2*n*t*cos(theta).
    // We approximate with NdotV, add a slow drainage gradient so the top
    // and bottom of the bubble look slightly different, and a time wobble
    // so the film breathes.
    float optical = NdotV * 0.9 + vLocalPos.y * 0.25 + sin(uTime * 0.45) * 0.08;
    vec3 iris = filmPalette(optical);

    vec3 diffuse = uBaseColor * uDirLightColor * NdotL;

    vec3 specular = vec3(0.0);
    if (NdotL > 0.0) {
      vec3 H = normalize(L + V);
      specular = vec3(0.95, 0.98, 1.0) * uSpecularScale * pow(max(dot(N, H), 0.0), uShininess);
    }

    // Base shading, then layer iridescence weighted by fresnel so only the
    // grazing rim picks up the full film color — the center stays translucent.
    vec3 color = uBaseColor * uAmbient + diffuse;
    color = mix(color, iris * 0.95, fresnel * uIridescence);
    color += specular;

    // Thinner in the center, denser at the rim — classic bubble feel.
    float alpha = clamp(uAlpha + fresnel * 0.5 + specular.r * 0.2, 0.08, 0.92);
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

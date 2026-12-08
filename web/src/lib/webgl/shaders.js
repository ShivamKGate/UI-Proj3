/**
 * Bubble lighting: two Blinn-Phong highlights (key + rim light), a view-angle
 * fresnel term, a reflected environment tint, and a thin-film palette that
 * swirls slowly so the soap film looks alive.
 *
 * Jiggle: vertices are displaced along the normal by a sum of sines
 * (amplitude uWobble, driven by a spring in BubbleScene) and dented toward
 * the cursor (uPoke along uPokeDir).
 */

export const bubbleVertexSource = `
  attribute vec3 aPosition;
  attribute vec3 aNormal;

  uniform mat4 uModel;
  uniform mat4 uView;
  uniform mat4 uProjection;
  uniform float uTime;
  uniform float uWobble;
  uniform float uPoke;
  uniform vec3 uPokeDir;
  uniform float uPhase;

  varying vec3 vNormal;
  varying vec3 vWorldPos;
  varying vec3 vLocalPos;
  varying float vFilmTime;

  void main() {
    vec3 p = aPosition;
    float t = uTime + uPhase;
    vFilmTime = uTime * 0.35 + uPhase;

    float a = p.y * 4.0 + t * 3.2;
    float b = p.x * 3.0 - t * 2.4;
    float c = p.z * 5.0 + t * 4.1;
    float wave = sin(a) * sin(b) * 0.6 + sin(c) * 0.4;

    float dent = pow(max(dot(aPosition, uPokeDir), 0.0), 3.0);
    p += aNormal * (wave * uWobble - dent * uPoke);

    // Tilt the normal by the slope of the same wave so highlights ripple too.
    float dx = sin(a) * cos(b) * 3.0 * 0.6;
    float dy = cos(a) * 4.0 * sin(b) * 0.6;
    vec3 n = normalize(aNormal - vec3(dx, dy, 0.0) * uWobble * 1.5);

    vec4 world = uModel * vec4(p, 1.0);
    vWorldPos = world.xyz;
    vLocalPos = aPosition;
    vNormal = normalize(mat3(uModel) * n);
    gl_Position = uProjection * uView * world;
  }
`

export const bubbleFragmentSource = `
  precision mediump float;

  uniform vec3 uCameraPos;
  uniform vec3 uDirLightDir;
  uniform float uAlpha;
  uniform float uShininess;
  uniform float uSpecularScale;
  uniform float uIridescence;
  uniform float uHover;
  uniform float uBackFace;

  varying vec3 vNormal;
  varying vec3 vWorldPos;
  varying vec3 vLocalPos;
  varying float vFilmTime;

  vec3 filmPalette(float t) {
    vec3 purple = vec3(0.62, 0.42, 0.95);
    vec3 cyan   = vec3(0.40, 0.85, 0.95);
    vec3 green  = vec3(0.45, 0.95, 0.62);
    vec3 pink   = vec3(0.98, 0.55, 0.85);
    float phase = fract(t);
    if (phase < 0.25) return mix(purple, cyan, smoothstep(0.0, 1.0, phase / 0.25));
    if (phase < 0.5) return mix(cyan, green, smoothstep(0.0, 1.0, (phase - 0.25) / 0.25));
    if (phase < 0.75) return mix(green, pink, smoothstep(0.0, 1.0, (phase - 0.5) / 0.25));
    return mix(pink, purple, smoothstep(0.0, 1.0, (phase - 0.75) / 0.25));
  }

  void main() {
    vec3 N = normalize(vNormal);
    vec3 V = normalize(uCameraPos - vWorldPos);
    if (uBackFace > 0.5) N = -N;

    float NdotV = clamp(dot(N, V), 0.0, 1.0);
    float fresnel = pow(1.0 - NdotV, 1.8);

    // Film thickness: drains toward the bottom and swirls over time.
    float t = vFilmTime;
    float swirl = sin(vLocalPos.x * 3.1 + t) * 0.5
                + sin(vLocalPos.y * 4.3 - t * 1.3) * 0.35
                + sin((vLocalPos.x + vLocalPos.z) * 5.7 + t * 0.7) * 0.15;
    float optical = NdotV * 0.85 - vLocalPos.y * 0.35 + swirl * 0.18;
    vec3 film = filmPalette(optical * 1.4);

    // Reflected environment: violet sky above, teal glow below.
    vec3 R = reflect(-V, N);
    vec3 env = mix(vec3(0.22, 0.18, 0.40), vec3(0.80, 0.66, 1.0), smoothstep(-0.2, 0.9, R.y));
    env += vec3(0.20, 0.70, 0.60) * smoothstep(0.3, -0.8, R.y) * 0.6;

    // Key light (crisp window highlight) + soft secondary rim light.
    vec3 L1 = normalize(uDirLightDir);
    vec3 H1 = normalize(L1 + V);
    float spec1 = pow(max(dot(N, H1), 0.0), uShininess) * uSpecularScale;

    vec3 L2 = normalize(vec3(0.55, -0.6, 0.55));
    vec3 H2 = normalize(L2 + V);
    float spec2 = pow(max(dot(N, H2), 0.0), uShininess * 0.35) * uSpecularScale * 0.45;

    float filmWeight = clamp(0.55 + fresnel * 0.3 + uHover * 0.1, 0.0, 1.0) * min(uIridescence, 1.0);
    vec3 color = mix(env, film * 1.15, filmWeight);
    color += vec3(1.0) * spec1 + vec3(0.8, 0.95, 1.0) * spec2;

    float alpha = uAlpha + fresnel * (0.6 + uIridescence * 0.25) + spec1 * 0.9 + spec2 * 0.5;
    if (uBackFace > 0.5) alpha *= 0.45;
    alpha = clamp(alpha, 0.0, 0.95);
    // Premultiplied output; coverage < alpha keeps the film reading as reflected light.
    gl_FragColor = vec4(color * alpha, alpha * 0.7);
  }
`

export const starVertexSource = `
  attribute vec3 aPosition;
  attribute float aSize;
  attribute float aSeed;

  uniform mat4 uView;
  uniform mat4 uProjection;
  uniform float uTime;
  uniform float uPixelRatio;

  varying float vBright;
  varying float vSeed;

  // Cubic Bézier (degree 3):
  // B(t) = (1-t)^3 P0 + 3(1-t)^2 t P1 + 3(1-t) t^2 P2 + t^3 P3
  vec3 cubicBezier(vec3 p0, vec3 p1, vec3 p2, vec3 p3, float t) {
    float u = 1.0 - t;
    float uu = u * u;
    float tt = t * t;
    float a = uu * u;
    float b = 3.0 * uu * t;
    float c = 3.0 * u * tt;
    float d = tt * t;
    return a * p0 + b * p1 + c * p2 + d * p3;
  }

  void main() {
    vSeed = aSeed;

    // Slow Bezier drift: open arc from P0 → P3 with pulls P1/P2.
    // Amplitude scales with depth so far stars still move on screen.
    float phase = aSeed * 6.2831853;
    float depth = max(-aPosition.z, 4.0);
    float amp = (0.22 + aSeed * 0.28) * (depth * 0.12);
    vec3 along = vec3(cos(phase), sin(phase * 0.85), cos(phase * 1.2) * 0.35);
    vec3 side  = vec3(-sin(phase), cos(phase * 1.1), sin(phase * 0.6) * 0.35);
    vec3 p0 = aPosition - along * amp;
    vec3 p3 = aPosition + along * amp;
    vec3 p1 = aPosition + side * amp * 1.15;
    vec3 p2 = aPosition - side * amp * 0.85;

    // Triangle wave on t: 0→1→0 so the star eases along the curve and back.
    // Loop period ~8–14s — slow, but clearly not frozen.
    float speed = 0.07 + aSeed * 0.06;
    float cycle = uTime * speed + aSeed;
    float t = abs(fract(cycle * 0.5) * 2.0 - 1.0);
    vec3 pos = cubicBezier(p0, p1, p2, p3, t);

    float twinkle = 0.7 + 0.3 * sin(uTime * (0.6 + aSeed * 2.4) + aSeed * 60.0);
    vBright = (0.55 + aSize * 0.45) * twinkle;
    gl_Position = uProjection * uView * vec4(pos, 1.0);
    gl_PointSize = mix(1.6, 6.0, aSize * aSize) * uPixelRatio;
  }
`

export const starFragmentSource = `
  precision mediump float;
  varying float vBright;
  varying float vSeed;

  void main() {
    vec2 p = gl_PointCoord * 2.0 - 1.0;
    float d = dot(p, p);
    if (d > 1.0) discard;

    float halo = (1.0 - d) * (1.0 - d);
    float core = smoothstep(0.25, 0.0, d);
    float a = min((halo * 0.4 + core) * vBright, 1.0);

    vec3 cool = vec3(0.78, 0.85, 1.0);
    vec3 violet = vec3(0.90, 0.76, 1.0);
    vec3 warm = vec3(1.0, 0.88, 0.78);
    vec3 color = mix(cool, violet, step(0.6, vSeed));
    color = mix(color, warm, step(0.92, vSeed));

    gl_FragColor = vec4(color * a, a);
  }
`

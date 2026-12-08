/**
 * matrix/vector helpers
 */

export function translation(x, y, z) {
  return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]
}

export function scaling(sx, sy, sz) {
  return [sx, 0, 0, 0, 0, sy, 0, 0, 0, 0, sz, 0, 0, 0, 0, 1]
}

/** result applies b first, then a */
export function multiply(a, b) {
  const result = new Array(16).fill(0)
  for (let col = 0; col < 4; col++) {
    for (let row = 0; row < 4; row++) {
      for (let k = 0; k < 4; k++) {
        result[col * 4 + row] += a[k * 4 + row] * b[col * 4 + k]
      }
    }
  }
  return result
}

export function perspective(fieldOfView, aspect, near, far) {
  const f = 1 / Math.tan(fieldOfView / 2)
  return [
    f / aspect, 0, 0, 0,
    0, f, 0, 0,
    0, 0, (far + near) / (near - far), -1,
    0, 0, (2 * far * near) / (near - far), 0,
  ]
}

export function subtract(a, b) {
  return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
}

export function dot(a, b) {
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}

export function cross(a, b) {
  return [
    a[1] * b[2] - a[2] * b[1],
    a[2] * b[0] - a[0] * b[2],
    a[0] * b[1] - a[1] * b[0],
  ]
}

export function normalize(a) {
  const length = Math.hypot(a[0], a[1], a[2])
  return [a[0] / length, a[1] / length, a[2] / length]
}

export function lookAt(eye, target, up) {
  const zAxis = normalize(subtract(eye, target))
  const xAxis = normalize(cross(up, zAxis))
  const yAxis = cross(zAxis, xAxis)

  return [
    xAxis[0], yAxis[0], zAxis[0], 0,
    xAxis[1], yAxis[1], zAxis[1], 0,
    xAxis[2], yAxis[2], zAxis[2], 0,
    -dot(xAxis, eye), -dot(yAxis, eye), -dot(zAxis, eye), 1,
  ]
}

/** camera basis vectors used by lookAt for unprojecting a screen ray */
export function cameraBasis(eye, target, up) {
  const zAxis = normalize(subtract(eye, target))
  const xAxis = normalize(cross(up, zAxis))
  const yAxis = cross(zAxis, xAxis)
  return { xAxis, yAxis, zAxis }
}

/**
 * screen pixel to a world ray through the camera, matching perspective + lookAt
 * @returns {{ origin: number[], dir: number[] }}
 */
export function screenRay(clientX, clientY, canvas, eye, target, up, fovY) {
  const rect = canvas.getBoundingClientRect()
  const ndcX = ((clientX - rect.left) / Math.max(rect.width, 1)) * 2 - 1
  const ndcY = -(((clientY - rect.top) / Math.max(rect.height, 1)) * 2 - 1)
  const aspect = rect.width / Math.max(rect.height, 1)
  const f = 1 / Math.tan(fovY / 2)

  const camDir = normalize([ndcX * aspect / f, ndcY / f, -1])
  const { xAxis, yAxis, zAxis } = cameraBasis(eye, target, up)

  const dir = normalize([
    xAxis[0] * camDir[0] + yAxis[0] * camDir[1] + zAxis[0] * camDir[2],
    xAxis[1] * camDir[0] + yAxis[1] * camDir[1] + zAxis[1] * camDir[2],
    xAxis[2] * camDir[0] + yAxis[2] * camDir[1] + zAxis[2] * camDir[2],
  ])

  return { origin: eye, dir }
}

/**
 * Cubic Bézier (degree 3)
 * B(t) = (1-t)³ P0 + 3(1-t)² t P1 + 3(1-t) t² P2 + t³ P3
 * @param {number[]} p0
 * @param {number[]} p1
 * @param {number[]} p2
 * @param {number[]} p3
 * @param {number} t in [0, 1]
 */
export function cubicBezier(p0, p1, p2, p3, t) {
  const u = 1 - t
  const uu = u * u
  const tt = t * t
  const a = uu * u // (1-t)^3
  const b = 3 * uu * t // 3(1-t)^2 t
  const c = 3 * u * tt // 3(1-t) t^2
  const d = tt * t // t^3
  return [
    a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1],
    a * p0[2] + b * p1[2] + c * p2[2] + d * p3[2],
  ]
}

/**
 * ray–sphere quadratic hit, returning nearest positive t or null
 * ray: O + tD with |D| = 1, sphere center C, radius r
 */
export function raySphere(origin, dir, center, radius) {
  const oc = subtract(origin, center)
  const halfB = dot(dir, oc)
  const c = dot(oc, oc) - radius * radius
  const disc = halfB * halfB - c
  if (disc < 0) return null
  const sqrtDisc = Math.sqrt(disc)
  const t0 = -halfB - sqrtDisc
  if (t0 >= 0) return t0
  const t1 = -halfB + sqrtDisc
  return t1 >= 0 ? t1 : null
}

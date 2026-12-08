
/**
 * @param {number} stacks latitude divisions
 * @param {number} slices longitude divisions
 * @returns {{ vertices: Float32Array, indices: Uint16Array, vertexCount: number }}
 */
export function createSphere(stacks = 28, slices = 36) {
  const positions = []
  const normals = []

  for (let i = 0; i <= stacks; i++) {
    const v = i / stacks
    const phi = v * Math.PI
    const sinPhi = Math.sin(phi)
    const cosPhi = Math.cos(phi)

    for (let j = 0; j <= slices; j++) {
      const u = j / slices
      const theta = u * Math.PI * 2
      const x = sinPhi * Math.cos(theta)
      const y = cosPhi
      const z = sinPhi * Math.sin(theta)
      positions.push(x, y, z)
      normals.push(x, y, z)
    }
  }

  const indices = []
  const row = slices + 1
  for (let i = 0; i < stacks; i++) {
    for (let j = 0; j < slices; j++) {
      const a = i * row + j
      const b = a + row
      indices.push(a, a + 1, b)
      indices.push(b, a + 1, b + 1)
    }
  }

  const interleaved = new Float32Array(positions.length * 2)
  for (let i = 0; i < positions.length / 3; i++) {
    const o = i * 6
    const p = i * 3
    interleaved[o] = positions[p]
    interleaved[o + 1] = positions[p + 1]
    interleaved[o + 2] = positions[p + 2]
    interleaved[o + 3] = normals[p]
    interleaved[o + 4] = normals[p + 1]
    interleaved[o + 5] = normals[p + 2]
  }

  return {
    vertices: interleaved,
    indices: new Uint16Array(indices),
    indexCount: indices.length,
  }
}

/**
 * star points spread to fill the camera frustum at every depth, with ~40%
 * clustered along a diagonal band so the field reads as a galaxy.
 * Layout per star: x, y, z, size, seed.
 * @param {number} count
 * @param {number} eyeZ camera z (stars sit behind the bubble plane)
 * @param {number} halfFovTan tan(fovY / 2)
 */
export function createStarField(count = 3400, eyeZ = 7.5, halfFovTan = 0.31) {
  const data = new Float32Array(count * 5)
  for (let i = 0; i < count; i++) {
    const o = i * 5
    const z = -3 - Math.random() * 30
    const halfH = (eyeZ - z) * halfFovTan

    const x = (Math.random() * 2 - 1) * halfH * 2.0
    let y
    if (Math.random() < 0.4) {
      const spread = Math.random() + Math.random() + Math.random() - 1.5
      y = x * 0.3 + spread * halfH * 0.18
    } else {
      y = (Math.random() * 2 - 1) * halfH * 1.05
    }

    data[o] = x
    data[o + 1] = y
    data[o + 2] = z
    data[o + 3] = Math.pow(Math.random(), 2.4)
    data[o + 4] = Math.random()
  }
  return { vertices: data, count }
}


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
      indices.push(a, b, a + 1)
      indices.push(b, b + 1, a + 1)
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

/** getting random star positions in a box */
export function createStarField(count = 900, spread = 18) {
  const data = new Float32Array(count * 4)
  for (let i = 0; i < count; i++) {
    const o = i * 4
    data[o] = (Math.random() * 2 - 1) * spread
    data[o + 1] = (Math.random() * 2 - 1) * spread * 0.65
    data[o + 2] = -4 - Math.random() * spread
    data[o + 3] = 0.4 + Math.random() * 0.6
  }
  return { vertices: data, count }
}

import {
  translation,
  scaling,
  multiply,
  perspective,
  lookAt,
  screenRay,
  raySphere,
} from './math.js'
import { createProgram, getUniforms, resizeCanvasToDisplaySize } from './glutils.js'
import { createSphere, createStarField } from './geometry.js'
import {
  bubbleVertexSource,
  bubbleFragmentSource,
  starVertexSource,
  starFragmentSource,
} from './shaders.js'
import { BUBBLES } from '../bubbles.js'

const EYE = [0, 0.15, 7.5]
const TARGET = [0, -0.15, 0]
const UP = [0, 1, 0]
const FOV = Math.PI / 5.2

function fallbackLayout() {
  const xs = [-3.2, -1.05, 1.05, 3.2]
  return BUBBLES.map((bubble, i) => ({
    id: bubble.id,
    x: xs[i],
    y: bubble.side === 'above' ? 1.05 : -1.05,
    z: 0,
    radius: 0.78,
    color: [0.58, 0.74, 0.96],
    scale: 1,
  }))
}

function lerp(a, b, t) {
  return a + (b - a) * t
}

/**
 * Cast a screen pixel into the z=0 world plane using the shared perspective
 * camera. Returns null if the ray is parallel to the plane.
 */
function screenToPlaneZ0(clientX, clientY, canvas) {
  const { origin, dir } = screenRay(clientX, clientY, canvas, EYE, TARGET, UP, FOV)
  if (Math.abs(dir[2]) < 1e-5) return null
  const t = -origin[2] / dir[2]
  return [origin[0] + dir[0] * t, origin[1] + dir[1] * t, 0]
}

export class BubbleScene {
  /**
   * @param {HTMLCanvasElement} canvas
   * @param {{ onHover?: (id: string | null) => void, onSelect?: (id: string | null) => void }} [handlers]
   */
  constructor(canvas, handlers = {}) {
    this.canvas = canvas
    this.onHover = handlers.onHover ?? (() => {})
    this.onSelect = handlers.onSelect ?? (() => {})

    this.gl = canvas.getContext('webgl', {
      alpha: true,
      antialias: true,
      premultipliedAlpha: false,
    })
    if (!this.gl) {
      throw new Error('WebGL is not available in this browser.')
    }

    this.bubbles = fallbackLayout()
    this.hoveredId = null
    this.selectedId = null
    /** external hover from timeline UI (takes priority with canvas hover merge) */
    this.uiHoveredId = null
    this.showSpheres = true
    this.reducedMotion = false

    this._raf = 0
    this._running = false
    this._startTime = performance.now()
    this._init()
  }

  setReducedMotion(flag) {
    this.reducedMotion = !!flag
  }

  _init() {
    const gl = this.gl

    this.bubbleProgram = createProgram(gl, bubbleVertexSource, bubbleFragmentSource)
    this.starProgram = createProgram(gl, starVertexSource, starFragmentSource)

    this.bubbleUniforms = getUniforms(gl, this.bubbleProgram, [
      'uModel',
      'uView',
      'uProjection',
      'uCameraPos',
      'uBaseColor',
      'uAlpha',
      'uAmbient',
      'uDirLightDir',
      'uDirLightColor',
      'uShininess',
      'uSpecularScale',
      'uTime',
      'uIridescence',
    ])
    this.starUniforms = getUniforms(gl, this.starProgram, ['uView', 'uProjection'])

    this.aBubblePos = gl.getAttribLocation(this.bubbleProgram, 'aPosition')
    this.aBubbleNormal = gl.getAttribLocation(this.bubbleProgram, 'aNormal')
    this.aStarPos = gl.getAttribLocation(this.starProgram, 'aPosition')
    this.aStarSize = gl.getAttribLocation(this.starProgram, 'aSize')

    const sphere = createSphere(32, 48)
    this.sphereIndexCount = sphere.indexCount

    this.sphereBuffer = gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER, this.sphereBuffer)
    gl.bufferData(gl.ARRAY_BUFFER, sphere.vertices, gl.STATIC_DRAW)

    this.sphereIndexBuffer = gl.createBuffer()
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.sphereIndexBuffer)
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, sphere.indices, gl.STATIC_DRAW)

    const stars = createStarField(1100, 20)
    this.starCount = stars.count
    this.starBuffer = gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER, this.starBuffer)
    gl.bufferData(gl.ARRAY_BUFFER, stars.vertices, gl.STATIC_DRAW)

    gl.enable(gl.DEPTH_TEST)
    gl.depthFunc(gl.LEQUAL)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
    gl.clearColor(0, 0, 0, 0)
  }

  start() {
    if (this._running) return
    this._running = true
    const tick = () => {
      if (!this._running) return
      this._updateScales()
      this.draw()
      this._raf = requestAnimationFrame(tick)
    }
    this._raf = requestAnimationFrame(tick)
  }

  stop() {
    this._running = false
    cancelAnimationFrame(this._raf)
  }

  destroy() {
    this.stop()
    const gl = this.gl
    gl.deleteBuffer(this.sphereBuffer)
    gl.deleteBuffer(this.sphereIndexBuffer)
    gl.deleteBuffer(this.starBuffer)
    gl.deleteProgram(this.bubbleProgram)
    gl.deleteProgram(this.starProgram)
  }

  setSelected(id) {
    this.selectedId = id
  }

  /** hover coming from HTML timeline buttons */
  setUiHovered(id) {
    this.uiHoveredId = id
    this._emitHover()
  }

  /**
   * Align the WebGL spheres to the on-screen CSS bubbles.
   * @param {Array<{ id: string, clientX: number, clientY: number, radiusPx: number }>} centers
   */
  syncFromDom(centers) {
    for (const center of centers) {
      const bubble = this.bubbles.find((b) => b.id === center.id)
      if (!bubble) continue
      const world = screenToPlaneZ0(center.clientX, center.clientY, this.canvas)
      if (!world) continue
      bubble.x = world[0]
      bubble.y = world[1]
      bubble.z = 0

      // Project a point `radiusPx` away on the X axis to the same plane to
      // derive the world-space radius at this depth.
      const edge = screenToPlaneZ0(
        center.clientX + center.radiusPx,
        center.clientY,
        this.canvas,
      )
      if (edge) {
        bubble.radius = Math.max(0.1, Math.hypot(edge[0] - world[0], edge[1] - world[1]))
      }
    }
  }

  /**
   * pick closest bubble under the cursor, returning id or null
   * @param {number} clientX
   * @param {number} clientY
   */
  pick(clientX, clientY) {
    const { origin, dir } = screenRay(
      clientX,
      clientY,
      this.canvas,
      EYE,
      TARGET,
      UP,
      FOV,
    )

    let bestId = null
    let bestT = Infinity

    for (const bubble of this.bubbles) {
      const radius = bubble.radius * Math.max(bubble.scale, 1)
      const t = raySphere(origin, dir, [bubble.x, bubble.y, bubble.z], radius)
      if (t !== null && t < bestT) {
        bestT = t
        bestId = bubble.id
      }
    }

    return bestId
  }

  handlePointerMove(clientX, clientY) {
    const id = this.pick(clientX, clientY)
    if (id !== this.hoveredId) {
      this.hoveredId = id
      this._emitHover()
    }
    return id
  }

  handlePointerLeave() {
    if (this.hoveredId !== null) {
      this.hoveredId = null
      this._emitHover()
    }
  }

  handleClick(clientX, clientY) {
    const id = this.pick(clientX, clientY)
    if (!id) return null
    const next = this.selectedId === id ? null : id
    this.selectedId = next
    this.onSelect(next)
    return next
  }

  _emitHover() {
    const active = this.uiHoveredId ?? this.hoveredId
    this.onHover(active)
  }

  _activeHoverId() {
    return this.uiHoveredId ?? this.hoveredId
  }

  _updateScales() {
    const hoverId = this._activeHoverId()
    const smoothing = this.reducedMotion ? 1 : 0.14
    for (const bubble of this.bubbles) {
      let target = 1
      if (bubble.id === this.selectedId) target = 1.18
      else if (bubble.id === hoverId) target = 1.1
      bubble.scale = lerp(bubble.scale, target, smoothing)
    }
  }

  draw() {
    const gl = this.gl
    const canvas = this.canvas
    resizeCanvasToDisplaySize(canvas)
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)

    const aspect = canvas.width / Math.max(canvas.height, 1)
    const proj = perspective(FOV, aspect, 0.1, 80)
    const view = lookAt(EYE, TARGET, UP)

    this._drawStars(view, proj)
    if (this.showSpheres) this._drawBubbles(view, proj)
  }

  _drawStars(view, proj) {
    const gl = this.gl
    gl.useProgram(this.starProgram)
    gl.uniformMatrix4fv(this.starUniforms.uView, false, view)
    gl.uniformMatrix4fv(this.starUniforms.uProjection, false, proj)

    gl.bindBuffer(gl.ARRAY_BUFFER, this.starBuffer)
    gl.enableVertexAttribArray(this.aStarPos)
    gl.vertexAttribPointer(this.aStarPos, 3, gl.FLOAT, false, 16, 0)
    gl.enableVertexAttribArray(this.aStarSize)
    gl.vertexAttribPointer(this.aStarSize, 1, gl.FLOAT, false, 16, 12)

    gl.depthMask(false)
    gl.drawArrays(gl.POINTS, 0, this.starCount)
    gl.depthMask(true)
  }

  _drawBubbles(view, proj) {
    const gl = this.gl
    const hoverId = this._activeHoverId()
    const time = this.reducedMotion ? 0 : (performance.now() - this._startTime) / 1000

    gl.useProgram(this.bubbleProgram)
    gl.uniformMatrix4fv(this.bubbleUniforms.uView, false, view)
    gl.uniformMatrix4fv(this.bubbleUniforms.uProjection, false, proj)
    gl.uniform3fv(this.bubbleUniforms.uCameraPos, EYE)
    gl.uniform3fv(this.bubbleUniforms.uDirLightDir, [0.45, 0.85, 0.35])
    gl.uniform1f(this.bubbleUniforms.uTime, time)

    const stride = 24
    gl.bindBuffer(gl.ARRAY_BUFFER, this.sphereBuffer)
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.sphereIndexBuffer)
    gl.enableVertexAttribArray(this.aBubblePos)
    gl.vertexAttribPointer(this.aBubblePos, 3, gl.FLOAT, false, stride, 0)
    gl.enableVertexAttribArray(this.aBubbleNormal)
    gl.vertexAttribPointer(this.aBubbleNormal, 3, gl.FLOAT, false, stride, 12)

    for (const pass of ['back', 'front']) {
      if (pass === 'back') {
        gl.cullFace(gl.FRONT)
        gl.enable(gl.CULL_FACE)
        gl.depthMask(false)
      } else {
        gl.cullFace(gl.BACK)
        gl.depthMask(true)
      }

      for (const bubble of this.bubbles) {
        const isSelected = bubble.id === this.selectedId
        const isHovered = bubble.id === hoverId
        const r = bubble.radius * bubble.scale

        const color = isSelected
          ? [0.78, 0.9, 1.0]
          : isHovered
            ? [0.72, 0.86, 1.0]
            : bubble.color

        const ambient = isSelected
          ? [0.3, 0.36, 0.5]
          : isHovered
            ? [0.26, 0.32, 0.44]
            : [0.2, 0.24, 0.34]

        const light = isSelected || isHovered ? [0.95, 0.96, 1.0] : [0.78, 0.82, 0.95]
        const alpha = isSelected ? 0.4 : isHovered ? 0.34 : 0.26
        const shininess = isSelected ? 80 : isHovered ? 70 : 60
        const specular = isSelected ? 1.25 : isHovered ? 1.1 : 0.9
        const iridescence = isSelected ? 1.15 : isHovered ? 1.0 : 0.85

        const model = multiply(
          translation(bubble.x, bubble.y, bubble.z),
          scaling(r, r, r),
        )

        gl.uniformMatrix4fv(this.bubbleUniforms.uModel, false, model)
        gl.uniform3fv(this.bubbleUniforms.uBaseColor, color)
        gl.uniform3fv(this.bubbleUniforms.uAmbient, ambient)
        gl.uniform3fv(this.bubbleUniforms.uDirLightColor, light)
        gl.uniform1f(this.bubbleUniforms.uAlpha, alpha)
        gl.uniform1f(this.bubbleUniforms.uShininess, shininess)
        gl.uniform1f(this.bubbleUniforms.uSpecularScale, specular)
        gl.uniform1f(this.bubbleUniforms.uIridescence, iridescence)
        gl.drawElements(gl.TRIANGLES, this.sphereIndexCount, gl.UNSIGNED_SHORT, 0)
      }
    }

    gl.disable(gl.CULL_FACE)
    gl.depthMask(true)
  }
}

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
const KEY_LIGHT = [-0.55, 0.72, 0.6]

function fallbackLayout() {
  const xs = [-3.2, -1.05, 1.05, 3.2]
  return BUBBLES.map((bubble, i) => ({
    id: bubble.id,
    x: xs[i],
    y: bubble.side === 'above' ? 1.05 : -1.05,
    z: 0,
    radius: 0.78,
    phase: i * 1.7,
    scale: 1,
    scaleV: 0,
    wob: 0.006,
    wobV: 0,
    poke: 0,
    pokeTarget: 0,
    pokeDir: [0, 0, 1],
    hover: 0,
    wasHovered: false,
  }))
}

function lerp(a, b, t) {
  return a + (b - a) * t
}

function clamp(v, lo, hi) {
  return Math.min(hi, Math.max(lo, v))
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
      premultipliedAlpha: true,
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

    this._pointerPx = null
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
      'uAlpha',
      'uDirLightDir',
      'uShininess',
      'uSpecularScale',
      'uTime',
      'uIridescence',
      'uWobble',
      'uPoke',
      'uPokeDir',
      'uPhase',
      'uHover',
      'uBackFace',
    ])
    this.starUniforms = getUniforms(gl, this.starProgram, [
      'uView',
      'uProjection',
      'uTime',
      'uPixelRatio',
    ])

    this.aBubblePos = gl.getAttribLocation(this.bubbleProgram, 'aPosition')
    this.aBubbleNormal = gl.getAttribLocation(this.bubbleProgram, 'aNormal')
    this.aStarPos = gl.getAttribLocation(this.starProgram, 'aPosition')
    this.aStarSize = gl.getAttribLocation(this.starProgram, 'aSize')
    this.aStarSeed = gl.getAttribLocation(this.starProgram, 'aSeed')

    const sphere = createSphere(48, 64)
    this.sphereIndexCount = sphere.indexCount

    this.sphereBuffer = gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER, this.sphereBuffer)
    gl.bufferData(gl.ARRAY_BUFFER, sphere.vertices, gl.STATIC_DRAW)

    this.sphereIndexBuffer = gl.createBuffer()
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.sphereIndexBuffer)
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, sphere.indices, gl.STATIC_DRAW)

    const stars = createStarField(3400, EYE[2], Math.tan(FOV / 2))
    this.starCount = stars.count
    this.starBuffer = gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER, this.starBuffer)
    gl.bufferData(gl.ARRAY_BUFFER, stars.vertices, gl.STATIC_DRAW)

    gl.enable(gl.DEPTH_TEST)
    gl.depthFunc(gl.LEQUAL)
    gl.enable(gl.BLEND)
    // Shaders output premultiplied color, matching the premultiplied canvas.
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    gl.clearColor(0, 0, 0, 0)
  }

  start() {
    if (this._running) return
    this._running = true
    const tick = () => {
      if (!this._running) return
      this._updatePhysics()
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
   * setting pointer position and calculating the speed of the pointer
   */
  setPointer(clientX, clientY) {
    const prev = this._pointerPx
    const speed = prev ? Math.hypot(clientX - prev[0], clientY - prev[1]) : 0
    this._pointerPx = [clientX, clientY]
    if (this.reducedMotion) return

    const world = screenToPlaneZ0(clientX, clientY, this.canvas)
    if (!world) return

    for (const bubble of this.bubbles) {
      const r = bubble.radius * bubble.scale
      const dx = (world[0] - bubble.x) / r
      const dy = (world[1] - bubble.y) / r
      const dist = Math.hypot(dx, dy)

      if (dist < 1.4) {
        bubble.wobV += Math.min(speed * 0.00025, 0.012) * (1.4 - dist)
      }
      if (dist < 1.1) {
        const len = Math.hypot(dx, dy, 0.9)
        bubble.pokeDir = [dx / len, dy / len, 0.9 / len]
        bubble.pokeTarget = 0.05 * clamp(1.4 - dist, 0, 1)
      } else {
        bubble.pokeTarget = 0
      }
    }
  }

  clearPointer() {
    this._pointerPx = null
    for (const bubble of this.bubbles) bubble.pokeTarget = 0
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

  /**
   * damped springs per bubble: scale pops with a small overshoot on hover,
   * wobble amplitude rings and settles, poke eases toward the cursor dent.
   */
  _updatePhysics() {
    const hoverId = this._activeHoverId()
    for (const bubble of this.bubbles) {
      const hovered = bubble.id === hoverId
      const selected = bubble.id === this.selectedId
      const targetScale = selected ? 1.12 : hovered ? 1.07 : 1

      if (this.reducedMotion) {
        bubble.scale = targetScale
        bubble.wob = 0
        bubble.poke = 0
        bubble.hover = hovered ? 1 : 0
        bubble.wasHovered = hovered
        continue
      }

      if (hovered && !bubble.wasHovered) {
        bubble.wobV += 0.028
        bubble.scaleV += 0.035
      }
      bubble.wasHovered = hovered

      bubble.scaleV += (targetScale - bubble.scale) * 0.12
      bubble.scaleV *= 0.8
      bubble.scale += bubble.scaleV

      const targetWob = hovered ? 0.018 : 0.006
      bubble.wobV += (targetWob - bubble.wob) * 0.06
      bubble.wobV *= 0.9
      bubble.wob = clamp(bubble.wob + bubble.wobV, -0.08, 0.08)

      bubble.poke = lerp(bubble.poke, hovered ? bubble.pokeTarget : 0, 0.12)
      bubble.hover = lerp(bubble.hover, hovered ? 1 : 0, 0.12)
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
    const time = this.reducedMotion ? 0 : (performance.now() - this._startTime) / 1000

    this._drawStars(view, proj, time)
    if (this.showSpheres) this._drawBubbles(view, proj, time)
  }

  _drawStars(view, proj, time) {
    const gl = this.gl
    gl.useProgram(this.starProgram)
    gl.uniformMatrix4fv(this.starUniforms.uView, false, view)
    gl.uniformMatrix4fv(this.starUniforms.uProjection, false, proj)
    gl.uniform1f(this.starUniforms.uTime, time)
    gl.uniform1f(this.starUniforms.uPixelRatio, Math.min(window.devicePixelRatio || 1, 2))

    const stride = 20
    gl.bindBuffer(gl.ARRAY_BUFFER, this.starBuffer)
    gl.enableVertexAttribArray(this.aStarPos)
    gl.vertexAttribPointer(this.aStarPos, 3, gl.FLOAT, false, stride, 0)
    gl.enableVertexAttribArray(this.aStarSize)
    gl.vertexAttribPointer(this.aStarSize, 1, gl.FLOAT, false, stride, 12)
    gl.enableVertexAttribArray(this.aStarSeed)
    gl.vertexAttribPointer(this.aStarSeed, 1, gl.FLOAT, false, stride, 16)

    gl.depthMask(false)
    gl.drawArrays(gl.POINTS, 0, this.starCount)
    gl.depthMask(true)

    gl.disableVertexAttribArray(this.aStarSeed)
  }

  _drawBubbles(view, proj, time) {
    const gl = this.gl
    const u = this.bubbleUniforms

    gl.useProgram(this.bubbleProgram)
    gl.uniformMatrix4fv(u.uView, false, view)
    gl.uniformMatrix4fv(u.uProjection, false, proj)
    gl.uniform3fv(u.uCameraPos, EYE)
    gl.uniform3fv(u.uDirLightDir, KEY_LIGHT)
    gl.uniform1f(u.uTime, time)

    const stride = 24
    gl.bindBuffer(gl.ARRAY_BUFFER, this.sphereBuffer)
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.sphereIndexBuffer)
    gl.enableVertexAttribArray(this.aBubblePos)
    gl.vertexAttribPointer(this.aBubblePos, 3, gl.FLOAT, false, stride, 0)
    gl.enableVertexAttribArray(this.aBubbleNormal)
    gl.vertexAttribPointer(this.aBubbleNormal, 3, gl.FLOAT, false, stride, 12)

    gl.enable(gl.CULL_FACE)
    gl.depthMask(false)

    for (const pass of ['back', 'front']) {
      gl.cullFace(pass === 'back' ? gl.FRONT : gl.BACK)
      gl.uniform1f(u.uBackFace, pass === 'back' ? 1 : 0)

      for (const bubble of this.bubbles) {
        const r = bubble.radius * bubble.scale
        const h = bubble.hover

        const model = multiply(
          translation(bubble.x, bubble.y, bubble.z),
          scaling(r, r, r),
        )

        gl.uniformMatrix4fv(u.uModel, false, model)
        gl.uniform1f(u.uAlpha, 0.025 + h * 0.02)
        gl.uniform1f(u.uShininess, 110)
        gl.uniform1f(u.uSpecularScale, 1.0 + h * 0.35)
        gl.uniform1f(u.uIridescence, 0.9 + h * 0.35)
        gl.uniform1f(u.uWobble, bubble.wob)
        gl.uniform1f(u.uPoke, bubble.poke)
        gl.uniform3fv(u.uPokeDir, bubble.pokeDir)
        gl.uniform1f(u.uPhase, bubble.phase)
        gl.uniform1f(u.uHover, h)
        gl.drawElements(gl.TRIANGLES, this.sphereIndexCount, gl.UNSIGNED_SHORT, 0)
      }
    }

    gl.disable(gl.CULL_FACE)
    gl.depthMask(true)
  }
}

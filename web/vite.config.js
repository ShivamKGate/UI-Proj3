import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'

const root = path.dirname(fileURLToPath(import.meta.url))
const exportsDir = path.resolve(root, '../data/exports')
const exportsLink = path.resolve(root, 'public/exports')

/**
 * Ensure public/exports is a directory junction to ../data/exports.
 * Git on Windows often checks in a broken text stub instead of a real link.
 */
function ensureExportsLink() {
  if (!fs.existsSync(exportsDir)) {
    console.warn(`[bubblewatch] missing research exports at ${exportsDir}`)
    return
  }

  try {
    const st = fs.lstatSync(exportsLink)
    if (st.isDirectory() || st.isSymbolicLink()) {
      // Already a real directory / junction / symlink.
      try {
        fs.readdirSync(exportsLink)
        return
      } catch {
        // Broken link — recreate.
        fs.rmSync(exportsLink, { recursive: true, force: true })
      }
    } else {
      // Plain file stub (e.g. text path) — remove.
      fs.unlinkSync(exportsLink)
    }
  } catch {
    // Does not exist yet.
  }

  try {
    const linkType = process.platform === 'win32' ? 'junction' : 'dir'
    fs.symlinkSync(exportsDir, exportsLink, linkType)
    console.log(`[bubblewatch] linked public/exports -> ${exportsDir}`)
  } catch (err) {
    console.warn('[bubblewatch] could not create public/exports junction:', err.message)
  }
}

ensureExportsLink()

export default defineConfig({
  base: process.env.GITHUB_PAGES === '1' ? '/UI-Proj3/' : '/',
  plugins: [svelte()],
  server: {
    fs: {
      allow: [path.resolve(root, '..')],
    },
  },
})

import React, { useEffect, useRef } from 'react'
import * as THREE from 'three'

export type SetupResult = {
  scene: THREE.Scene
  camera: THREE.PerspectiveCamera
  renderer: THREE.WebGLRenderer
  dispose?: () => void
}

export type ThreeSetup = (ctx: {
  canvas: HTMLCanvasElement
  size: { width: number; height: number }
  pixelRatio: number
}) => SetupResult

type Props = {
  setup: ThreeSetup
}

export const ThreeCanvas: React.FC<Props> = ({ setup }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const rafRef = useRef<number>()
  const resultRef = useRef<SetupResult | null>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const resize = () => {
      const width = canvas.clientWidth
      const height = canvas.clientHeight
      const pixelRatio = Math.min(window.devicePixelRatio || 1, 2)
      const res = resultRef.current
      if (res) {
        res.camera.aspect = width / height
        res.camera.updateProjectionMatrix()
        res.renderer.setPixelRatio(pixelRatio)
        res.renderer.setSize(width, height, false)
      }
      return { width, height, pixelRatio }
    }

    const size = resize()
    const { scene, camera, renderer, dispose } = setup({
      canvas,
      size,
      pixelRatio: size.pixelRatio
    })
    resultRef.current = { scene, camera, renderer, dispose }

    const render = () => {
      renderer.render(scene, camera)
      rafRef.current = requestAnimationFrame(render)
    }
    rafRef.current = requestAnimationFrame(render)

    const onResize = () => resize()
    window.addEventListener('resize', onResize)

    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current)
      window.removeEventListener('resize', onResize)
      if (dispose) dispose()
      renderer.dispose()
    }
  }, [setup])

  return (
    <canvas ref={canvasRef} style={{ width: '100%', height: '100%', display: 'block' }} />
  )
}



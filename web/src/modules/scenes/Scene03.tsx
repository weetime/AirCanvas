import React, { useMemo } from 'react'
import * as THREE from 'three'
import { ThreeCanvas, ThreeSetup } from '../ThreeCanvas'

const setup: ThreeSetup = ({ canvas, size, pixelRatio }) => {
  const scene = new THREE.Scene()
  scene.background = new THREE.Color('#0b0f19')

  const camera = new THREE.PerspectiveCamera(60, size.width / size.height, 0.1, 1000)
  camera.position.set(0, 1.2, 3.2)

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
  renderer.setSize(size.width, size.height, false)
  renderer.setPixelRatio(pixelRatio)

  scene.add(new THREE.AmbientLight('#223', 0.7))
  const dir = new THREE.DirectionalLight('#ffffff', 0.8)
  dir.position.set(1, 2, 2)
  scene.add(dir)

  const ringCount = 20
  const group = new THREE.Group()
  for (let i = 0; i < ringCount; i++) {
    const radius = 0.2 + i * 0.08
    const tube = 0.015
    const geo = new THREE.TorusGeometry(radius, tube, 12, 64)
    const mat = new THREE.MeshStandardMaterial({ color: new THREE.Color().setHSL(i / ringCount, 0.6, 0.55) })
    const mesh = new THREE.Mesh(geo, mat)
    mesh.rotation.x = Math.random() * Math.PI
    mesh.rotation.y = Math.random() * Math.PI
    group.add(mesh)
  }
  scene.add(group)

  const clock = new THREE.Clock()
  const animate = () => {
    const t = clock.getElapsedTime()
    group.rotation.x = Math.sin(t * 0.4) * 0.3
    group.rotation.y = t * 0.2
  }
  renderer.setAnimationLoop(animate)

  return { scene, camera, renderer, dispose: () => {
    group.traverse(obj => {
      if ((obj as any).geometry) (obj as any).geometry.dispose()
      if ((obj as any).material) (obj as any).material.dispose()
    })
  } }
}

export const Scene03: React.FC = () => {
  const memoSetup = useMemo(() => setup, [])
  return <ThreeCanvas setup={memoSetup} />
}



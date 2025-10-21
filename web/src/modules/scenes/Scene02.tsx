import React, { useMemo } from 'react'
import * as THREE from 'three'
import { ThreeCanvas, ThreeSetup } from '../ThreeCanvas'

const setup: ThreeSetup = ({ canvas, size, pixelRatio }) => {
  const scene = new THREE.Scene()
  scene.background = new THREE.Color('#0b0f19')

  const camera = new THREE.PerspectiveCamera(60, size.width / size.height, 0.1, 1000)
  camera.position.set(0, 0.6, 2.6)

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
  renderer.setSize(size.width, size.height, false)
  renderer.setPixelRatio(pixelRatio)

  scene.add(new THREE.AmbientLight('#889', 0.8))
  const light = new THREE.PointLight('#88ccff', 10, 10)
  light.position.set(0, 0, 2)
  scene.add(light)

  const particleCount = 1000
  const positions = new Float32Array(particleCount * 3)
  for (let i = 0; i < particleCount; i++) {
    const i3 = i * 3
    positions[i3 + 0] = (Math.random() - 0.5) * 6
    positions[i3 + 1] = (Math.random() - 0.5) * 4
    positions[i3 + 2] = (Math.random() - 0.5) * 6
  }
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
  const material = new THREE.PointsMaterial({ size: 0.025, color: '#60a5fa' })
  const points = new THREE.Points(geometry, material)
  scene.add(points)

  const clock = new THREE.Clock()
  const animate = () => {
    const t = clock.getElapsedTime()
    points.rotation.y = t * 0.1
  }
  renderer.setAnimationLoop(animate)

  return { scene, camera, renderer, dispose: () => {
    geometry.dispose()
    material.dispose()
  } }
}

export const Scene02: React.FC = () => {
  const memoSetup = useMemo(() => setup, [])
  return <ThreeCanvas setup={memoSetup} />
}



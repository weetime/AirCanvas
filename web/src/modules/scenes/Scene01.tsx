import React, { useMemo } from 'react'
import * as THREE from 'three'
import { ThreeCanvas, ThreeSetup } from '../ThreeCanvas'

const setup: ThreeSetup = ({ canvas, size, pixelRatio }) => {
  const scene = new THREE.Scene()
  scene.background = new THREE.Color('#0b0f19')

  const camera = new THREE.PerspectiveCamera(60, size.width / size.height, 0.1, 1000)
  camera.position.set(0, 1.5, 4)

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
  renderer.setSize(size.width, size.height, false)
  renderer.setPixelRatio(pixelRatio)

  const light = new THREE.DirectionalLight('#ffffff', 1)
  light.position.set(2, 3, 4)
  scene.add(new THREE.AmbientLight('#334', 0.6))
  scene.add(light)

  const geometry = new THREE.BoxGeometry(1, 1, 1)
  const material = new THREE.MeshStandardMaterial({ color: '#3b82f6', metalness: 0.2, roughness: 0.4 })
  const cube = new THREE.Mesh(geometry, material)
  scene.add(cube)

  const clock = new THREE.Clock()
  const animate = () => {
    const t = clock.getElapsedTime()
    cube.rotation.x = t * 0.6
    cube.rotation.y = t * 0.8
  }
  renderer.setAnimationLoop(animate)

  return { scene, camera, renderer, dispose: () => {
    geometry.dispose()
    material.dispose()
  } }
}

export const Scene01: React.FC = () => {
  const memoSetup = useMemo(() => setup, [])
  return <ThreeCanvas setup={memoSetup} />
}



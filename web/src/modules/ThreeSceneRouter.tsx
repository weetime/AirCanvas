import React, { useCallback, useEffect, useMemo, useState } from 'react'
import { Scene01 } from './scenes/Scene01'
import { Scene02 } from './scenes/Scene02'
import { Scene03 } from './scenes/Scene03'

type SceneItem = { key: string; label: string; element: React.ReactNode }

export const ThreeSceneRouter: React.FC = () => {
  const scenes = useMemo<SceneItem[]>(() => ([
    { key: 'scene-01', label: 'Rotating Cube', element: <Scene01 /> },
    { key: 'scene-02', label: 'Particle Field', element: <Scene02 /> },
    { key: 'scene-03', label: 'Animated Rings', element: <Scene03 /> },
  ]), [])

  const [index, setIndex] = useState(0)

  const clamp = useCallback((i: number) => {
    if (i < 0) return scenes.length - 1
    if (i >= scenes.length) return 0
    return i
  }, [scenes.length])

  const switchTo = useCallback((i: number) => {
    setIndex(clamp(i))
  }, [clamp])

  useEffect(() => {
    ;(window as any).aircanvasSwitch = (i: number) => switchTo(i)
    return () => { delete (window as any).aircanvasSwitch }
  }, [switchTo])

  useEffect(() => {
    const handler = (ev: MessageEvent) => {
      if (!ev || !ev.data) return
      try {
        const msg = typeof ev.data === 'string' ? JSON.parse(ev.data) : ev.data
        if (msg && msg.type === 'aircanvas:switchScene' && typeof msg.index === 'number') {
          switchTo(msg.index)
        } else if (msg && msg.type === 'aircanvas:nextScene') {
          switchTo(index + 1)
        } else if (msg && msg.type === 'aircanvas:prevScene') {
          switchTo(index - 1)
        }
      } catch (_) {}
    }
    window.addEventListener('message', handler)
    return () => window.removeEventListener('message', handler)
  }, [index, switchTo])

  return (
    <div style={{ height: '100vh', width: '100vw', background: '#0b0f19', color: '#fff', overflow: 'hidden' }}>
      <header style={{ padding: '12px 16px', fontSize: 14, borderBottom: '1px solid #1f2a44', display: 'flex', alignItems: 'center', gap: 12 }}>
        <strong>AirCanvas 3D Screens</strong>
        <span style={{ opacity: 0.7 }}>|</span>
        <span style={{ opacity: 0.8 }}>{index + 1} / {scenes.length} - {scenes[index].label}</span>
        <span style={{ marginLeft: 'auto', opacity: 0.7 }}>Use window.aircanvasSwitch(n) or postMessage.</span>
      </header>
      <div style={{ position: 'absolute', top: 48, left: 0, right: 0, bottom: 0 }}>
        {scenes[index].element}
      </div>
    </div>
  )
}



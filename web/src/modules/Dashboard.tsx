import React, { useEffect, useRef } from 'react'
import * as echarts from 'echarts'

export const Dashboard: React.FC = () => {
  const chartRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!chartRef.current) return
    const chart = echarts.init(chartRef.current)

    chart.setOption({
      title: { text: 'AirCanvas Realtime Metrics' },
      tooltip: {},
      xAxis: { type: 'category', data: Array.from({ length: 20 }, (_, i) => `${i}`) },
      yAxis: { type: 'value' },
      series: [
        { name: 'FPS', type: 'line', data: Array.from({ length: 20 }, () => Math.round(Math.random() * 30 + 15)) }
      ]
    })

    const interval = setInterval(() => {
      const option = chart.getOption()
      const series = option.series?.[0] as any
      const xAxis = option.xAxis?.[0] as any
      if (!series || !xAxis) return
      const data: number[] = series.data as number[]
      const labels: string[] = xAxis.data as string[]
      data.shift();
      data.push(Math.round(Math.random() * 30 + 15));
      labels.shift();
      labels.push(String(Number(labels[labels.length - 1]) + 1));
      chart.setOption({ series: [{ ...series, data }], xAxis: [{ ...xAxis, data: labels }] })
    }, 1000)

    const handleResize = () => chart.resize()
    window.addEventListener('resize', handleResize)

    return () => {
      clearInterval(interval)
      window.removeEventListener('resize', handleResize)
      chart.dispose()
    }
  }, [])

  return (
    <div style={{ height: '100vh', width: '100vw', background: '#0b0f19', color: '#fff' }}>
      <header style={{ padding: '16px 24px', fontSize: 18, borderBottom: '1px solid #1f2a44' }}>
        AirCanvas 可视化大屏
      </header>
      <main style={{ padding: 24 }}>
        <div style={{ height: 400, background: '#101826', borderRadius: 8, padding: 12 }}>
          <div ref={chartRef} style={{ height: '100%' }} />
        </div>
      </main>
    </div>
  )
}

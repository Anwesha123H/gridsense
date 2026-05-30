import { useState, useEffect } from 'react'
import axios from 'axios'

const API = 'http://localhost:8000'

const SEVERITY_COLORS = {
  high: '#f38ba8',
  medium: '#fab387',
  low: '#a6e3a1',
  none: '#45475a'
}

const FEEDER_NAMES = [
  'Jorhat-I', 'Jorhat-II', 'Jorhat-III',
  'Garmur', 'Kakojan-Kalakhowa', 'Murmuria'
]

function FeederCard({ feeder, events }) {
  const latest = events.find(e => e.feeder_id === feeder)
  const severity = latest?.severity || 'none'
  const color = SEVERITY_COLORS[severity]
  const isAnomaly = severity !== 'none'

  return (
    <div style={{
      background: '#313244',
      borderRadius: '8px',
      padding: '14px',
      borderLeft: `4px solid ${color}`,
      width: '100%'
    }}>
      <div style={{ color: '#cdd6f4', fontSize: '13px', fontWeight: '600', marginBottom: '6px' }}>
        {feeder}
      </div>
      <div style={{
        display: 'inline-block',
        background: color,
        color: '#1e1e2e',
        fontSize: '10px',
        fontWeight: 'bold',
        padding: '2px 8px',
        borderRadius: '4px',
        textTransform: 'uppercase',
        marginBottom: '6px'
      }}>
        {isAnomaly ? latest.event_type : 'NORMAL'}
      </div>
      {latest && (
        <div style={{ color: '#6c7086', fontSize: '11px' }}>
          V dev: {(latest.features.voltage_deviation * 100).toFixed(2)}% |
          THD: {latest.features.thd_mean.toFixed(1)}%
        </div>
      )}
    </div>
  )
}

function AlertCard({ event }) {
  const color = SEVERITY_COLORS[event.severity] || '#89b4fa'
  const time = new Date(event.timestamp).toLocaleTimeString()

  return (
    <div style={{
      background: '#313244',
      borderRadius: '8px',
      padding: '16px',
      marginBottom: '10px',
      borderLeft: `4px solid ${color}`
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div style={{ flex: 1 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
            <span style={{
              background: color, color: '#1e1e2e',
              fontSize: '11px', fontWeight: 'bold',
              padding: '2px 8px', borderRadius: '4px',
              textTransform: 'uppercase'
            }}>
              {event.severity}
            </span>
            <span style={{ color: '#89b4fa', fontSize: '12px', fontWeight: '600' }}>
              {event.feeder_id}
            </span>
            <span style={{ color: '#cdd6f4', fontSize: '13px' }}>
              {event.event_type}
            </span>
          </div>
          <p style={{ color: '#a6adc8', fontSize: '13px', margin: '0 0 6px', lineHeight: '1.5' }}>
            {event.explanation}
          </p>
          <div style={{ display: 'flex', gap: '16px', fontSize: '11px', color: '#6c7086' }}>
            <span>V dev: {(event.features.voltage_deviation * 100).toFixed(2)}%</span>
            <span>THD: {event.features.thd_mean.toFixed(1)}%</span>
            <span>Current: {event.features.current_mean.toFixed(0)}A</span>
            <span>Score: {event.anomaly_score.toFixed(3)}</span>
          </div>
        </div>
        <div style={{ color: '#6c7086', fontSize: '12px', marginLeft: '12px' }}>
          {time}
        </div>
      </div>
    </div>
  )
}

function StatsBar({ stats }) {
  if (!stats) return null
  return (
    <div style={{ display: 'flex', gap: '12px', marginBottom: '20px' }}>
      {[
        { label: 'Total Anomalies', value: stats.total_anomalies, color: '#89b4fa' },
        { label: 'High Severity', value: stats.high_severity, color: '#f38ba8' },
        { label: 'Active Feeders', value: 6, color: '#a6e3a1' },
      ].map(stat => (
        <div key={stat.label} style={{
          background: '#313244', borderRadius: '8px',
          padding: '14px 20px', flex: 1, textAlign: 'center'
        }}>
          <div style={{ color: stat.color, fontSize: '24px', fontWeight: 'bold' }}>
            {stat.value}
          </div>
          <div style={{ color: '#6c7086', fontSize: '12px', marginTop: '4px' }}>
            {stat.label}
          </div>
        </div>
      ))}
    </div>
  )
}

function App() {
  const [events, setEvents] = useState([])
  const [stats, setStats] = useState(null)
  const [lastUpdated, setLastUpdated] = useState(null)

  const fetchData = async () => {
    try {
      const [eventsRes, statsRes] = await Promise.all([
        axios.get(`${API}/events?limit=50`),
        axios.get(`${API}/stats`)
      ])
      setEvents(eventsRes.data)
      setStats(statsRes.data)
      setLastUpdated(new Date().toLocaleTimeString())
    } catch (err) {
      console.error('Failed to fetch:', err)
    }
  }

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 10000)
    return () => clearInterval(interval)
  }, [])

  const anomalies = events.filter(e => e.severity !== 'none')

  return (
    <div style={{
      minHeight: '100vh',
      background: '#181825',
      padding: '24px',
      fontFamily: 'system-ui, sans-serif'
    }}>
      <div style={{ maxWidth: '1000px', margin: '0 auto' }}>

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
          <div>
            <h1 style={{ color: '#cdd6f4', margin: 0, fontSize: '24px' }}>
              ⚡ GridSense
            </h1>
            <p style={{ color: '#6c7086', margin: '4px 0 0', fontSize: '13px' }}>
              132/33kV Garmur GSS — Real-time power quality monitoring
            </p>
          </div>
          <div style={{ color: '#6c7086', fontSize: '12px' }}>
            {lastUpdated ? `Last updated: ${lastUpdated}` : 'Connecting...'}
          </div>
        </div>

        <StatsBar stats={stats} />

        <div style={{ marginBottom: '20px' }}>
          <h3 style={{ color: '#cdd6f4', margin: '0 0 12px' }}>33kV Feeder Status</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px' }}>
            {FEEDER_NAMES.map(feeder => (
              <FeederCard key={feeder} feeder={feeder} events={events} />
            ))}
          </div>
        </div>

        <div>
          <h3 style={{ color: '#cdd6f4', margin: '0 0 12px' }}>
            Recent Anomalies {anomalies.length > 0 && `(${anomalies.length})`}
          </h3>
          {anomalies.length === 0 ? (
            <div style={{
              color: '#6c7086', textAlign: 'center',
              padding: '40px', background: '#313244',
              borderRadius: '8px'
            }}>
              All feeders normal — no anomalies detected
            </div>
          ) : (
            anomalies.map(event => (
              <AlertCard key={event.id} event={event} />
            ))
          )}
        </div>

      </div>
    </div>
  )
}

export default App
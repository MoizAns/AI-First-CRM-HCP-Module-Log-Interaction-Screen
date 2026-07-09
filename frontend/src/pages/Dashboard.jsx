import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { Link } from 'react-router-dom'
import api from '../api/axios'
import { fetchAnalytics } from '../store/analyticsSlice'
import { fetchInteractions } from '../store/interactionSlice'
import styles from './Dashboard.module.css'

export default function Dashboard() {
  const dispatch = useDispatch()
  const { data: analytics, status } = useSelector((s) => s.analytics)
  const { items: interactions } = useSelector((s) => s.interaction)

  useEffect(() => {
    dispatch(fetchAnalytics())
    dispatch(fetchInteractions())
  }, [dispatch])

  const handleSeed = async () => {
    await api.post('/seed')
    dispatch(fetchAnalytics())
    dispatch(fetchInteractions())
  }

  const cards = [
    {
      label: 'Total HCPs',
      value: analytics?.total_hcps ?? '—',
      sub: 'Doctors in your territory',
      accent: 'brand',
    },
    {
      label: 'Total Interactions',
      value: analytics?.total_interactions ?? '—',
      sub: 'Logged visits, calls & meetings',
      accent: 'brand',
    },
    {
      label: 'Positive Sentiment',
      value: analytics?.positive_sentiment_count ?? '—',
      sub: 'Interactions with positive tone',
      accent: 'positive',
    },
    {
      label: 'Upcoming Follow-Ups',
      value: analytics?.upcoming_follow_ups ?? '—',
      sub: 'Scheduled from today onward',
      accent: 'accent',
    },
  ]

  return (
    <div>
      <div className={styles.headerRow}>
        <div className="page-header">
          <h1>Dashboard</h1>
          <p>A quick pulse on your HCP engagement, powered by the LangGraph analytics tool.</p>
        </div>
        <div className={styles.headerActions}>
          <button className="btn btn-outline" onClick={handleSeed}>
            Load Demo Data
          </button>
          <Link to="/log-interaction" className="btn btn-primary">
            + Log Interaction
          </Link>
        </div>
      </div>

      <div className={styles.cardGrid}>
        {cards.map((c) => (
          <div key={c.label} className={`card ${styles.statCard} ${styles[c.accent]}`}>
            <div className={styles.statLabel}>{c.label}</div>
            <div className={styles.statValue}>{c.value}</div>
            <div className={styles.statSub}>{c.sub}</div>
          </div>
        ))}
      </div>

      {analytics?.most_discussed_products?.length > 0 && (
        <div className={`card ${styles.productsCard}`}>
          <h3>Most Discussed Products</h3>
          <div className={styles.productsList}>
            {analytics.most_discussed_products.map((p) => (
              <div key={p.product} className={styles.productRow}>
                <span>{p.product}</span>
                <div className={styles.productBarTrack}>
                  <div
                    className={styles.productBarFill}
                    style={{
                      width: `${(p.count / analytics.most_discussed_products[0].count) * 100}%`,
                    }}
                  />
                </div>
                <span className={styles.productCount}>{p.count}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className={`card ${styles.recentCard}`}>
        <div className={styles.recentHeader}>
          <h3>Recent Interactions</h3>
          <Link to="/history" className="text-muted">
            View all →
          </Link>
        </div>
        {status === 'loading' && interactions.length === 0 && (
          <p className={styles.emptyState}>Loading...</p>
        )}
        {interactions.length === 0 && status !== 'loading' && (
          <p className={styles.emptyState}>
            No interactions yet. Click "Load Demo Data" or log your first interaction.
          </p>
        )}
        {Array.isArray(interactions) &&interactions.slice(0, 5).map((i) => (
          <div key={i.id} className={styles.recentRow}>
            <div>
              <div className={styles.recentHcp}>{i.hcp_name || 'Unknown HCP'}</div>
              <div className="text-muted">{i.summary || i.raw_notes}</div>
            </div>
            <span
              className={`badge ${
                i.sentiment === 'Positive'
                  ? 'badge-positive'
                  : i.sentiment === 'Negative'
                  ? 'badge-negative'
                  : 'badge-neutral'
              }`}
            >
              {i.sentiment || 'Neutral'}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

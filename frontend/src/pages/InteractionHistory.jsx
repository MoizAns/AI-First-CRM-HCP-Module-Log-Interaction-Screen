import { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchInteractions } from '../store/interactionSlice'
import styles from './InteractionHistory.module.css'

const SENTIMENT_FILTERS = ['All', 'Positive', 'Neutral', 'Negative']

export default function InteractionHistory() {
  const dispatch = useDispatch()
  const { items: interactions, status } = useSelector((s) => s.interaction)
  const [filter, setFilter] = useState('All')

  useEffect(() => {
    dispatch(fetchInteractions())
  }, [dispatch])

  const filtered =
    filter === 'All' ? interactions : interactions.filter((i) => i.sentiment === filter)

  return (
    <div>
      <div className="page-header">
        <h1>Interaction History</h1>
        <p>Every logged interaction, structured or AI-captured, in one place.</p>
      </div>

      <div className={styles.filterRow}>
        {SENTIMENT_FILTERS.map((f) => (
          <button
            key={f}
            className={filter === f ? `${styles.filterChip} ${styles.filterChipActive}` : styles.filterChip}
            onClick={() => setFilter(f)}
          >
            {f}
          </button>
        ))}
      </div>

      <div className={`card ${styles.tableCard}`}>
        <div className={styles.tableHeader}>
          <span>HCP</span>
          <span>Type</span>
          <span>Summary</span>
          <span>Products</span>
          <span>Follow-up</span>
          <span>Sentiment</span>
        </div>

        {status === 'loading' && interactions.length === 0 && (
          <p className={styles.emptyState}>Loading interactions...</p>
        )}
        {filtered.length === 0 && status !== 'loading' && (
          <p className={styles.emptyState}>No interactions match this filter.</p>
        )}

        {filtered.map((i) => (
          <div key={i.id} className={styles.tableRow}>
            <span className={styles.hcpCell}>{i.hcp_name || 'Unknown'}</span>
            <span>
              <span className={styles.typeTag}>{i.interaction_type}</span>
            </span>
            <span className={styles.summaryCell}>{i.summary || i.raw_notes || '—'}</span>
            <span className="text-muted">{i.products_discussed?.join(', ') || '—'}</span>
            <span className="text-muted">{i.follow_up_date || '—'}</span>
            <span>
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
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

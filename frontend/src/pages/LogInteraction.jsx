import { useState } from 'react'
import StructuredForm from '../components/StructuredForm.jsx'
import ChatLogger from '../components/ChatLogger.jsx'
import styles from './LogInteraction.module.css'

export default function LogInteraction() {
  const [tab, setTab] = useState('form')

  return (
    <div>
      <div className="page-header">
        <h1>Log Interaction</h1>
        <p>Capture an HCP interaction using a structured form, or describe it naturally to the AI agent.</p>
      </div>

      <div className={styles.tabBar}>
        <button
          className={tab === 'form' ? `${styles.tab} ${styles.tabActive}` : styles.tab}
          onClick={() => setTab('form')}
        >
          Structured Form
        </button>
        <button
          className={tab === 'chat' ? `${styles.tab} ${styles.tabActive}` : styles.tab}
          onClick={() => setTab('chat')}
        >
          AI Chat Logger
        </button>
      </div>

      <div className={`card ${styles.panel}`}>
        {tab === 'form' ? <StructuredForm /> : <ChatLogger />}
      </div>
    </div>
  )
}

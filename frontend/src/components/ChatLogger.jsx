import { useEffect, useRef, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { sendChatMessage } from '../store/chatSlice'
import styles from './ChatLogger.module.css'
import { extractInteractionThunk } from '../store/interactionSlice'

const SUGGESTIONS = [
  'I met Dr Shah today. Discussed CardioPlus. He is interested but concerned about pricing. Follow up next Friday.',
  'Had a call with Dr Mehta about GlucoBalance dosage. He seemed neutral, wants more clinical data.',
  'What are my current interaction analytics?',
  "What's the follow-up recommendation for Dr Nair?",
]

export default function ChatLogger() {
  const dispatch = useDispatch()
  const { messages, status } = useSelector((s) => s.chat)
  const [input, setInput] = useState('')
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, status])

  const handleSend = async (text) => {
  const message = (text ?? input).trim()

  if (!message || status === 'loading') return

  // Existing chatbot response
  dispatch(sendChatMessage({ message }))

  // NEW: AI extraction for auto-form fill
  dispatch(extractInteractionThunk(message))

  setInput('')
}

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className={styles.wrapper}>
      <div className={styles.messages}>
        {messages.length === 0 && (
          <div className={styles.emptyState}>
            <div className={styles.emptyIcon}>💬</div>
            <h3>Log an interaction conversationally</h3>
            <p>Describe your visit in plain language — the LangGraph agent will extract, summarize, and save it.</p>
            <div className={styles.suggestions}>
              {SUGGESTIONS.map((s) => (
                <button key={s} className={styles.suggestionChip} onClick={() => handleSend(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m, idx) => (
          <div
            key={idx}
            className={m.role === 'user' ? styles.bubbleUserRow : styles.bubbleAssistantRow}
          >
            <div className={m.role === 'user' ? styles.bubbleUser : styles.bubbleAssistant}>
              {m.text}
              {m.meta && (
                <div className={styles.metaCard}>
                  {m.meta.tool_used && (
                    <div className={styles.metaRow}>
                      <span className={styles.metaLabel}>Tool used</span>
                      <span className={styles.metaToolTag}>{m.meta.tool_used}</span>
                    </div>
                  )}
                  {m.meta.sentiment && (
                    <div className={styles.metaRow}>
                      <span className={styles.metaLabel}>Sentiment</span>
                      <span
                        className={`badge ${
                          m.meta.sentiment === 'Positive'
                            ? 'badge-positive'
                            : m.meta.sentiment === 'Negative'
                            ? 'badge-negative'
                            : 'badge-neutral'
                        }`}
                      >
                        {m.meta.sentiment}
                      </span>
                    </div>
                  )}
                  {m.meta.products_discussed?.length > 0 && (
                    <div className={styles.metaRow}>
                      <span className={styles.metaLabel}>Products</span>
                      <span>{m.meta.products_discussed.join(', ')}</span>
                    </div>
                  )}
                  {m.meta.action_items?.length > 0 && (
                    <div className={styles.metaRow}>
                      <span className={styles.metaLabel}>Action items</span>
                      <span>{m.meta.action_items.join(', ')}</span>
                    </div>
                  )}
                  {m.meta.follow_up_recommendation && (
                    <div className={styles.metaRow}>
                      <span className={styles.metaLabel}>Follow-up</span>
                      <span>{m.meta.follow_up_recommendation}</span>
                    </div>
                  )}
                  {m.meta.interaction_id && (
                    <div className={styles.savedTag}>✓ Saved to CRM</div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {status === 'loading' && (
          <div className={styles.bubbleAssistantRow}>
            <div className={styles.bubbleAssistant}>
              <span className={styles.typingDots}>
                <span></span>
                <span></span>
                <span></span>
              </span>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className={styles.inputRow}>
        <textarea
          className={styles.input}
          placeholder="Describe your HCP interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={2}
        />
        <button className="btn btn-primary" onClick={() => handleSend()} disabled={status === 'loading'}>
          Send
        </button>
      </div>
    </div>
  )
}

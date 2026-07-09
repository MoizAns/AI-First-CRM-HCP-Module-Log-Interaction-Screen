import { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchHCPs } from '../store/hcpSlice'
import { createInteraction } from '../store/interactionSlice'
import styles from './StructuredForm.module.css'

const INTERACTION_TYPES = ['Visit', 'Call', 'Meeting', 'Conference']

const EMPTY_FORM = {
  hcp_id: '',
  interaction_type: 'Visit',
  raw_notes: '',
  products_discussed: '',
  follow_up_date: '',
}

export default function StructuredForm() {
  const dispatch = useDispatch()
  const { items: hcps } = useSelector((s) => s.hcp)
  const [form, setForm] = useState(EMPTY_FORM)
  const [saving, setSaving] = useState(false)
  const [savedMsg, setSavedMsg] = useState('')

  useEffect(() => {
    dispatch(fetchHCPs())
  }, [dispatch])

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.hcp_id) return
    setSaving(true)
    setSavedMsg('')

    const payload = {
      hcp_id: form.hcp_id,
      interaction_type: form.interaction_type,
      raw_notes: form.raw_notes,
      summary: form.raw_notes,
      sentiment: 'Neutral',
      products_discussed: form.products_discussed
        ? form.products_discussed.split(',').map((p) => p.trim()).filter(Boolean)
        : [],
      follow_up_date: form.follow_up_date || null,
      action_items: [],
    }

    await dispatch(createInteraction(payload))
    setSaving(false)
    setSavedMsg('Interaction logged successfully.')
    setForm(EMPTY_FORM)
  }

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      <div className="form-group">
        <label>Select HCP</label>
        <select
          className="form-control"
          name="hcp_id"
          value={form.hcp_id}
          onChange={handleChange}
          required
        >
          <option value="">Choose a doctor...</option>
          {
          Array.isArray(hcps) && hcps.map((h) => (
            <option key={h.id} value={h.id}>
              {h.name} {h.specialization ? `— ${h.specialization}` : ''}
            </option>
          ))}
        </select>
      </div>

      <div className="form-group">
        <label>Interaction Type</label>
        <select
          className="form-control"
          name="interaction_type"
          value={form.interaction_type}
          onChange={handleChange}
        >
          {INTERACTION_TYPES.map((t) => (
            <option key={t} value={t}>
              {t}
            </option>
          ))}
        </select>
      </div>

      <div className="form-group">
        <label>Notes</label>
        <textarea
          className="form-control"
          name="raw_notes"
          value={form.raw_notes}
          onChange={handleChange}
          placeholder="What was discussed during the interaction?"
        />
      </div>

      <div className="form-group">
        <label>Products Discussed</label>
        <input
          className="form-control"
          name="products_discussed"
          value={form.products_discussed}
          onChange={handleChange}
          placeholder="CardioPlus, GlucoBalance (comma-separated)"
        />
      </div>

      <div className="form-group">
        <label>Follow-Up Date</label>
        <input
          className="form-control"
          type="date"
          name="follow_up_date"
          value={form.follow_up_date}
          onChange={handleChange}
        />
      </div>

      <button className="btn btn-primary" type="submit" disabled={saving}>
        {saving ? 'Saving...' : 'Submit Interaction'}
      </button>

      {savedMsg && <p className={styles.savedMsg}>{savedMsg}</p>}
    </form>
  )
}

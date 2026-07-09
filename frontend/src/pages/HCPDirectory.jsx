import { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchHCPs, createHCP } from '../store/hcpSlice'
import styles from './HCPDirectory.module.css'

const EMPTY_FORM = { name: '', specialization: '', hospital: '', city: '' }

export default function HCPDirectory() {
  const dispatch = useDispatch()
  const { items: hcps, status } = useSelector((s) => s.hcp)
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState(EMPTY_FORM)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    dispatch(fetchHCPs())
  }, [dispatch])

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.name.trim()) return
    setSaving(true)
    await dispatch(createHCP(form))
    setSaving(false)
    setForm(EMPTY_FORM)
    setShowForm(false)
  }

  return (
    <div>
      <div className={styles.headerRow}>
        <div className="page-header">
          <h1>HCP Directory</h1>
          <p>Healthcare professionals in your territory.</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm((s) => !s)}>
          {showForm ? 'Cancel' : '+ Add HCP'}
        </button>
      </div>

      {showForm && (
        <form className={`card ${styles.formCard}`} onSubmit={handleSubmit}>
          <div className={styles.formGrid}>
            <div className="form-group">
              <label>Name</label>
              <input
                className="form-control"
                name="name"
                value={form.name}
                onChange={handleChange}
                placeholder="Dr. Jane Doe"
                required
              />
            </div>
            <div className="form-group">
              <label>Specialization</label>
              <input
                className="form-control"
                name="specialization"
                value={form.specialization}
                onChange={handleChange}
                placeholder="Cardiologist"
              />
            </div>
            <div className="form-group">
              <label>Hospital</label>
              <input
                className="form-control"
                name="hospital"
                value={form.hospital}
                onChange={handleChange}
                placeholder="City General Hospital"
              />
            </div>
            <div className="form-group">
              <label>City</label>
              <input
                className="form-control"
                name="city"
                value={form.city}
                onChange={handleChange}
                placeholder="Mumbai"
              />
            </div>
          </div>
          <button className="btn btn-primary" type="submit" disabled={saving}>
            {saving ? 'Saving...' : 'Save HCP'}
          </button>
        </form>
      )}

      <div className={styles.grid}>
        {status === 'loading' && hcps.length === 0 && <p className="text-muted">Loading HCPs...</p>}
        {hcps.length === 0 && status !== 'loading' && (
          <p className="text-muted">No HCPs yet. Add one or load demo data from the Dashboard.</p>
        )}
        {hcps.map((h) => (
          <div key={h.id} className={`card ${styles.hcpCard}`}>
            <div className={styles.avatar}>{h.name?.charAt(0) || '?'}</div>
            <div>
              <div className={styles.hcpName}>{h.name}</div>
              <div className="text-muted">{h.specialization || 'General Practice'}</div>
              <div className={styles.hcpMeta}>
                {h.hospital || 'Independent'} · {h.city || 'Unknown city'}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

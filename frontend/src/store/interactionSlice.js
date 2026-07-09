import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../api/axios'

/* =========================
   Existing CRUD Thunks
========================= */

export const fetchInteractions = createAsyncThunk(
  'interaction/fetchInteractions',
  async (hcpId) => {
    const res = await api.get('/interactions', {
      params: hcpId ? { hcp_id: hcpId } : {},
    })
    return res.data
  }
)

export const createInteraction = createAsyncThunk(
  'interaction/createInteraction',
  async (payload) => {
    const res = await api.post('/interactions', payload)
    return res.data
  }
)

export const updateInteraction = createAsyncThunk(
  'interaction/updateInteraction',
  async ({ id, changes }) => {
    const res = await api.put(`/interactions/${id}`, changes)
    return res.data
  }
)

/* =========================
   AI Extraction Thunk
========================= */

export const extractInteractionThunk = createAsyncThunk(
  'interaction/extractFromChat',
  async (message, { rejectWithValue }) => {
    try {
      const res = await api.post('/agent/extract-interaction', {
        message,
      })

      return res.data.data
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail ||
          error.message ||
          'Extraction failed'
      )
    }
  }
)

/* =========================
   Initial Form State
========================= */

const initialFormState = {
  hcp_name: '',
  interaction_type: '',
  date: '',
  time: '',
  attendees: [],
  topics_discussed: '',
  materials_shared: [],
  sentiment: '',
  products_discussed: [],
  follow_up_date: '',
  action_items: [],
  summary: '',
}

/* =========================
   Slice
========================= */

const interactionSlice = createSlice({
  name: 'interaction',

  initialState: {
    items: [],
    status: 'idle',
    error: null,

    form: { ...initialFormState },
    aiStatus: 'idle',
    aiError: null,
  },

  reducers: {
    updateField: (state, action) => {
      const { field, value } = action.payload
      state.form[field] = value
    },

    resetForm: (state) => {
      state.form = { ...initialFormState }
      state.aiStatus = 'idle'
      state.aiError = null
    },
  },

  extraReducers: (builder) => {
    builder

      /* CRUD */

      .addCase(fetchInteractions.pending, (state) => {
        state.status = 'loading'
      })

      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.items = action.payload
      })

      .addCase(fetchInteractions.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error.message
      })

      .addCase(createInteraction.fulfilled, (state, action) => {
        state.items.unshift(action.payload)
      })

      .addCase(updateInteraction.fulfilled, (state, action) => {
        const idx = state.items.findIndex(
          (i) => i.id === action.payload.id
        )

        if (idx !== -1) {
          state.items[idx] = action.payload
        }
      })

      /* AI Extraction */

      .addCase(extractInteractionThunk.pending, (state) => {
        state.aiStatus = 'loading'
        state.aiError = null
      })

      .addCase(extractInteractionThunk.fulfilled, (state, action) => {
        state.aiStatus = 'succeeded'

        state.form = {
          ...state.form,
          ...Object.fromEntries(
            Object.entries(action.payload || {}).filter(
              ([, value]) =>
                value !== null &&
                value !== undefined
            )
          ),
        }
      })

      .addCase(extractInteractionThunk.rejected, (state, action) => {
        state.aiStatus = 'failed'
        state.aiError = action.payload
      })
  },
})

export const { updateField, resetForm } =
  interactionSlice.actions

export default interactionSlice.reducer
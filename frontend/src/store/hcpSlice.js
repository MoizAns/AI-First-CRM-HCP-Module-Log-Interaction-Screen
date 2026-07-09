import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../api/axios'

export const fetchHCPs = createAsyncThunk('hcp/fetchHCPs', async () => {
  const res = await api.get('/hcp')
  return res.data
})

export const createHCP = createAsyncThunk('hcp/createHCP', async (payload) => {
  const res = await api.post('/hcp', payload)
  return res.data
})

const hcpSlice = createSlice({
  name: 'hcp',
  initialState: {
    items: [],
    status: 'idle',
    error: null,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchHCPs.pending, (state) => {
        state.status = 'loading'
      })
      .addCase(fetchHCPs.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.items = action.payload
      })
      .addCase(fetchHCPs.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error.message
      })
      .addCase(createHCP.fulfilled, (state, action) => {
        state.items.unshift(action.payload)
      })
  },
})

export default hcpSlice.reducer

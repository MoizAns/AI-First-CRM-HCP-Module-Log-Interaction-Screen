import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../api/axios'

export const sendChatMessage = createAsyncThunk(
  'chat/sendChatMessage',
  async ({ message, hcpId }) => {
    const res = await api.post('/agent/chat', {
      message,
      hcp_id: hcpId || null,
    })

    return {
      message,
      aiResult: res.data,
    }
  }
)

export const extractInteraction = createAsyncThunk(
  'chat/extractInteraction',
  async (message) => {
    const res = await api.post('/agent/extract-interaction', {
      message,
    })

    return res.data
  }
)

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [],
    status: 'idle',
    error: null,
  },
  reducers: {
    resetChat: (state) => {
      state.messages = []
      state.status = 'idle'
      state.error = null
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state, action) => {
        state.status = 'loading'

        state.messages.push({
          role: 'user',
          text: action.meta.arg.message,
        })
      })

      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.status = 'succeeded'

        const { aiResult } = action.payload

        state.messages.push({
          role: 'assistant',
          text: aiResult.response,
          meta: aiResult,
        })
      })

      .addCase(sendChatMessage.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error.message

        state.messages.push({
          role: 'assistant',
          text: 'Sorry, something went wrong processing that. Please try again.',
        })
      })
  },
})

export const { resetChat } = chatSlice.actions
export default chatSlice.reducer
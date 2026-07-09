# Demo Video Script — AI-First CRM (HCP Interaction Management)

**Target length: 10–15 minutes**

---

## 1. Project Introduction (1 min)

> "Hi, I'm [Name], and this is my submission for the AI-First CRM assignment —
> an HCP Interaction Management module built for pharmaceutical field
> representatives. The core idea: reps can log a doctor visit either through a
> traditional structured form, or by just typing a natural-language note, and
> an AI agent handles extraction, summarization, sentiment detection, and
> saving — automatically."

Show the running app at `localhost:5173`, Dashboard visible.

---

## 2. Architecture (1.5 min)

Open the README architecture diagram (or a slide).

> "The stack is React with Redux Toolkit on the frontend, FastAPI with
> SQLAlchemy on the backend, PostgreSQL via Supabase for storage, and a
> LangGraph agent powered by Groq — using gemma2-9b-it as the primary model
> with llama-3.3-70b-versatile as an automatic fallback."

Briefly point out: frontend → REST API → LangGraph agent → 5 tools → database.

---

## 3. Dashboard (1.5 min)

- Click "Load Demo Data" to seed 5 doctors + 10 interactions.
- Walk through the four stat cards: Total HCPs, Total Interactions, Positive
  Sentiment, Upcoming Follow-Ups.
- Point out the "Most Discussed Products" bar chart and "Recent Interactions"
  list — both driven by the `/analytics` endpoint, which internally reuses the
  `interaction_analytics` tool.

---

## 4. HCP Management (1.5 min)

- Navigate to HCP Directory.
- Show the seeded doctor cards (name, specialization, hospital, city).
- Click "+ Add HCP", fill in a new doctor, save it, and show it appear
  instantly (Redux Toolkit async thunk + optimistic list update).

---

## 5. Structured Form Logging (2 min)

- Navigate to Log Interaction → Structured Form tab.
- Select an HCP, choose interaction type "Visit", write notes, add products
  ("CardioPlus, GlucoBalance"), pick a follow-up date, submit.
- Show the success message, then jump to Interaction History to confirm the
  new row appears.

---

## 6. AI Chat Logging (2.5 min)

- Switch to the AI Chat Logger tab.
- Type: *"I met Dr Shah today. Discussed CardioPlus. He is interested but
  concerned about pricing. Follow up next Friday."*
- Narrate while waiting for the response:
  > "This message goes to POST /agent/chat, which runs it through the
  > LangGraph state graph."
- When the response streams in, point out:
  - The natural-language confirmation.
  - The metadata card: tool used (`log_interaction`), sentiment (Positive),
    products (CardioPlus), follow-up recommendation, and the "✓ Saved to CRM"
    confirmation tag.
- Try a second message: *"What are my current interaction analytics?"* to show
  intent detection correctly routing to the `interaction_analytics` tool
  instead of logging a new interaction.

---

## 7. LangGraph Flow Walkthrough (2 min)

Open `backend/app/ai/graph.py` in the editor.

> "The graph has four nodes: intent_detection, tool_selection, tool_execution,
> and llm_response, wired with StateGraph and a typed AgentState."

- Point to `INTENT_TO_TOOL` mapping.
- Point to `node_tool_execution`, showing how `log_interaction` calls the
  entity-extraction prompt, resolves relative dates ("next Friday") via
  `_resolve_relative_date`, then calls `crm_tools.tool_log_interaction`.
- Point to `node_llm_response` generating the final natural-language reply.

---

## 8. Demonstration of All 5 Tools (2.5 min)

Using the chat interface, trigger each tool with a targeted message:

1. **log_interaction** — "Had a call with Dr Mehta about GlucoBalance dosage,
   he seemed neutral."
2. **get_hcp_profile** — "Tell me about Dr Nair."
3. **generate_follow_up** — "What's the best follow-up for a doctor who liked
   OncoShield but wants more trial data?"
4. **interaction_analytics** — "Give me my interaction analytics."
5. **edit_interaction** — briefly show via Interaction History (structured
   edit path) or mention the `PUT /interactions/{id}` endpoint and the
   `edit_interaction` tool in code, since editing via chat needs an explicit
   interaction ID.

---

## 9. Database Records (1.5 min)

- Open Supabase Table Editor (or `psql`/pgAdmin) showing the `hcp` and
  `interaction` tables populated with real rows, including AI-generated
  `summary`, `sentiment`, `products_discussed`, and `action_items` columns.
- Optionally show `http://localhost:8000/docs` (FastAPI Swagger UI) and run
  `GET /interactions` live to confirm the API response shape.

---

## 10. Conclusion (1 min)

> "To summarize: this project delivers both structured and conversational HCP
> interaction logging, a mandatory LangGraph agent with 5 working tools, Groq
> integration with automatic fallback, a clean Redux-driven React frontend,
> and a PostgreSQL/Supabase backend — all runnable locally in under five
> minutes. Thanks for watching!"

End on the Dashboard view.

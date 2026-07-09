import React from "react";
import { useDispatch, useSelector } from "react-redux";
import { updateField } from "../store/slices/interactionSlice";

const InteractionForm = () => {
  const dispatch = useDispatch();
  const form = useSelector((state) => state.interaction.form);

  const handleChange = (field) => (e) => {
    dispatch(updateField({ field, value: e.target.value }));
  };

  // For array fields, store as comma-separated text for simple editing
  const handleArrayChange = (field) => (e) => {
    const value = e.target.value.split(",").map((v) => v.trim()).filter(Boolean);
    dispatch(updateField({ field, value }));
  };

  return (
    <form className="interaction-form">
      <label>
        HCP Name
        <input value={form.hcp_name} onChange={handleChange("hcp_name")} />
      </label>

      <label>
        Interaction Type
        <select value={form.interaction_type} onChange={handleChange("interaction_type")}>
          <option value="">Select...</option>
          <option value="Meeting">Meeting</option>
          <option value="Call">Call</option>
          <option value="Email">Email</option>
          <option value="Virtual Meeting">Virtual Meeting</option>
          <option value="Conference">Conference</option>
          <option value="Other">Other</option>
        </select>
      </label>

      <label>
        Date
        <input type="date" value={form.date || ""} onChange={handleChange("date")} />
      </label>

      <label>
        Time
        <input type="time" value={form.time || ""} onChange={handleChange("time")} />
      </label>

      <label>
        Attendees (comma-separated)
        <input
          value={(form.attendees || []).join(", ")}
          onChange={handleArrayChange("attendees")}
        />
      </label>

      <label>
        Topics Discussed
        <textarea value={form.topics_discussed} onChange={handleChange("topics_discussed")} />
      </label>

      <label>
        Materials Shared (comma-separated)
        <input
          value={(form.materials_shared || []).join(", ")}
          onChange={handleArrayChange("materials_shared")}
        />
      </label>

      <label>
        Sentiment
        <select value={form.sentiment} onChange={handleChange("sentiment")}>
          <option value="">Select...</option>
          <option value="Positive">Positive</option>
          <option value="Neutral">Neutral</option>
          <option value="Negative">Negative</option>
        </select>
      </label>

      <label>
        Products Discussed (comma-separated)
        <input
          value={(form.products_discussed || []).join(", ")}
          onChange={handleArrayChange("products_discussed")}
        />
      </label>

      <label>
        Follow-up Date
        <input
          type="date"
          value={form.follow_up_date || ""}
          onChange={handleChange("follow_up_date")}
        />
      </label>

      <label>
        Action Items (comma-separated)
        <input
          value={(form.action_items || []).join(", ")}
          onChange={handleArrayChange("action_items")}
        />
      </label>

      <label>
        Summary
        <textarea value={form.summary} onChange={handleChange("summary")} />
      </label>
    </form>
  );
};

export default InteractionForm;
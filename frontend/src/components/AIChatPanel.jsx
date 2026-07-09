import React, { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { extractInteractionThunk } from "../store/slices/interactionSlice";

const AIChatPanel = () => {
  const dispatch = useDispatch();
  const [chatMessage, setChatMessage] = useState("");

  const aiStatus = useSelector((state) => state.interaction.aiStatus);
  const aiError = useSelector((state) => state.interaction.aiError);

  const isLoading = aiStatus === "loading";

  const handleAiLog = async () => {
    if (!chatMessage.trim()) return;
    dispatch(extractInteractionThunk(chatMessage.trim()));
  };

  return (
    <div className="ai-chat-panel">
      <h3 className="ai-chat-panel__title">AI Assistant</h3>

      <textarea
        className="ai-chat-panel__input"
        placeholder='e.g. "Today I met Dr. Smith and discussed Product X efficacy..."'
        value={chatMessage}
        onChange={(e) => setChatMessage(e.target.value)}
        rows={5}
        disabled={isLoading}
      />

      <div className="ai-chat-panel__actions">
        <button
          className="ai-chat-panel__log-btn"
          onClick={handleAiLog}
          disabled={isLoading || !chatMessage.trim()}
        >
          {isLoading ? "Extracting..." : "AI Log"}
        </button>
      </div>

      {aiStatus === "succeeded" && (
        <p className="ai-chat-panel__success">
          Form auto-filled from your message. Review and edit as needed.
        </p>
      )}

      {aiStatus === "failed" && (
        <p className="ai-chat-panel__error">
          {aiError || "Could not extract structured data. Please fill the form manually."}
        </p>
      )}
    </div>
  );
};

export default AIChatPanel;
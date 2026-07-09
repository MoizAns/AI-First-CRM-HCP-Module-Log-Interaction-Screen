import axiosInstance from "./axiosInstance"; // your existing configured Axios instance

/**
 * Calls the backend AI agent to extract structured interaction data
 * from a free-text chat message.
 *
 * @param {string} message - Free text typed by the rep in the AI chat.
 * @param {string|null} referenceDate - Optional YYYY-MM-DD to resolve relative dates.
 * @returns {Promise<{success: boolean, data: object|null, error: string|null}>}
 */
export const extractInteractionFromMessage = async (message, referenceDate = null) => {
  try {
    const response = await axiosInstance.post("/agent/extract-interaction", {
      message,
      reference_date: referenceDate,
    });
    return response.data;
  } catch (error) {
    const detail =
      error?.response?.data?.detail ||
      error?.message ||
      "Failed to reach AI extraction service.";
    return { success: false, data: null, raw_message: message, error: detail };
  }
};
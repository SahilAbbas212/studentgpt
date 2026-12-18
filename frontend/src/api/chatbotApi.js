import API from "./axios";

export const askQuestion = async (question, {aiTone, responseLength, language}) => {
  const response = await API.post("/chat/", {
    question, tone: aiTone, length: responseLength, language,
  });
  return response.data;
};
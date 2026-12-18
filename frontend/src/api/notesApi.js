import API from "./axios";

export const uploadFile = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await API.post(
    "/upload/",
    formData,
    {
      headers: {
        "Content-Type": "multipart/form-data"
      }
    }
  );

  if (response.data.truncated) alert("Only the first 5,000 characters were imported.");
  return response.data;
};

export const generateNotes = async (text) => {
  const response = await API.post(
    "/notes/",
    { text }
  );

  if (response.data.truncated) alert("Only the first 5,000 characters were imported.");
  return response.data;
};
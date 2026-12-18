import axios from "axios";

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "https://studentgpt-backend.onrender.com/api",
  timeout: 60000,
});

API.interceptors.request.use(config => {
  const token = localStorage.getItem("token");
  if (token && !config.url.startsWith("/auth/")) config.headers.Authorization = "Bearer " + token;
  return config;
});

API.interceptors.response.use(response => response, error => {
  const { response, config } = error;
  if (response?.status === 401 && config.headers.Authorization === "Bearer " + localStorage.getItem("token")) {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    window.location.replace("/login");
  }
  const detail = response?.data?.detail;
  error.message = typeof detail === "string" ? detail :
    response ? "Service unavailable. Please retry later." :
    "Cannot reach StudentGPT. Check your connection and retry.";
  return Promise.reject(error);
});
export default API;

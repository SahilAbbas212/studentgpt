import { Navigate } from "react-router-dom";
import { useEffect, useState } from "react";
import API from "../api/axios";

export default function ProtectedRoute({ children }) {
  const token = localStorage.getItem("token");
  const [status, setStatus] = useState("checking");
  useEffect(() => {
    if (!token) return;
    const controller = new AbortController();
    API.get("/auth/me", {signal: controller.signal, headers: {Authorization: "Bearer " + token}})
      .then(({data}) => {
        if (JSON.parse(localStorage.getItem("user"))?.id !== data.id) {
          localStorage.setItem("user", JSON.stringify(data));
          window.location.reload();
        } else setStatus("ready");
      })
      .catch(() => { if (!controller.signal.aborted) setStatus("failed"); });
    return () => controller.abort();
  }, [token]);
  if (!token) return <Navigate to="/login" replace />;
  if (status === "failed") return <div role="alert" className="p-8">Unable to verify your session. <button onClick={() => window.location.reload()}>Retry</button> · <a href="/login">Sign in</a></div>;
  return status === "ready" ? children : <div role="status" className="p-8">Checking session…</div>;
}

import { lazy, Suspense } from "react";
import { Routes, Route, Navigate }
from "react-router-dom";

const Login = lazy(() => import("../pages/Login"));
const Register = lazy(() => import("../pages/Register"));

const Dashboard = lazy(() => import("../pages/Dashboard"));
const Notes = lazy(() => import("../pages/Notes"));
const Quiz = lazy(() => import("../pages/Quiz"));
const Flashcards = lazy(() => import("../pages/Flashcards"));
const Chatbot = lazy(() => import("../pages/Chatbot"));
const Analytics = lazy(() => import("../pages/Analytics"));
const Timetable = lazy(() => import("../pages/Timetable"));
const Settings = lazy(() => import("../pages/Settings"));
const PomodoroPage = lazy(() => import("../pages/PomodoroPage"));

import ProtectedRoute from
"../components/ProtectedRoute";

function AppRoutes() {

  return (

    <Suspense fallback={<div role="status" className="p-8 text-cyan-500">Loading…</div>}><Routes>

      {/* ✅ PUBLIC ROUTES */}

      <Route
        path="/login"
        element={<Login />}
      />

      <Route
        path="/register"
        element={<Register />}
      />

      {/* ✅ DASHBOARD */}

      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        }
      />

      {/* ✅ NOTES */}

      <Route
        path="/notes"
        element={
          <ProtectedRoute>
            <Notes />
          </ProtectedRoute>
        }
      />

      {/* ✅ QUIZ */}

      <Route
        path="/quiz"
        element={
          <ProtectedRoute>
            <Quiz />
          </ProtectedRoute>
        }
      />

      {/* ✅ FLASHCARDS */}

      <Route
        path="/flashcards"
        element={
          <ProtectedRoute>
            <Flashcards />
          </ProtectedRoute>
        }
      />

      {/* ✅ CHATBOT */}

      <Route
        path="/chatbot"
        element={
          <ProtectedRoute>
            <Chatbot />
          </ProtectedRoute>
        }
      />

      {/* ✅ ANALYTICS */}

      <Route
        path="/analytics"
        element={
          <ProtectedRoute>
            <Analytics />
          </ProtectedRoute>
        }
      />

      {/* ✅ TIMETABLE */}

      <Route
        path="/timetable"
        element={
          <ProtectedRoute>
            <Timetable />
          </ProtectedRoute>
        }
      />

      {/* ✅ SETTINGS */}

      <Route
        path="/settings"
        element={
          <ProtectedRoute>
            <Settings />
          </ProtectedRoute>
        }
      />

      {/* ✅ POMODORO */}

      <Route
        path="/pomodoro"
        element={
          <ProtectedRoute>
            <PomodoroPage />
          </ProtectedRoute>
        }
      />

      {/* ✅ UNKNOWN ROUTES */}

      <Route
        path="*"
        element={
          <Navigate to="/" />
        }
      />

    </Routes></Suspense>
  );
}

export default AppRoutes;
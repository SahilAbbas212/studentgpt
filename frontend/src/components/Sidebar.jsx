import { Link, useLocation } from "react-router-dom";
import { FaHome, FaStickyNote, FaBook, FaLayerGroup, FaRobot, FaChartPie, FaCalendarAlt, FaCog, FaClock, FaSignOutAlt, FaTimes, FaGraduationCap } from "react-icons/fa";

const menu = [
  { name: "Dashboard", icon: FaHome, path: "/" },
  { name: "Smart notes", icon: FaStickyNote, path: "/notes" },
  { name: "Quizzes", icon: FaBook, path: "/quiz" },
  { name: "Flashcards", icon: FaLayerGroup, path: "/flashcards" },
  { name: "Study assistant", icon: FaRobot, path: "/chatbot" },
  { name: "Study planner", icon: FaCalendarAlt, path: "/timetable" },
  { name: "Focus timer", icon: FaClock, path: "/pomodoro" },
  { name: "Analytics", icon: FaChartPie, path: "/analytics" },
  { name: "Settings", icon: FaCog, path: "/settings" },
];

export default function Sidebar({ closeSidebar }) {
  const { pathname } = useLocation();
  let user = {};
  try { user = JSON.parse(localStorage.getItem("user") || "{}") || {}; } catch { /* Treat invalid cached data as an empty profile. */ }
  const name = user.name || "Student";
  return (
    <div className="sticky top-0 flex h-screen w-[260px] flex-col overflow-y-auto border-r border-slate-200 bg-white px-4 py-6 dark:border-slate-800 dark:bg-slate-950">
      <div className="flex items-center justify-between px-2">
        <Link to="/" className="flex items-center gap-3" onClick={closeSidebar}>
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-lg text-white"><FaGraduationCap /></span>
          <span><span className="block text-lg font-bold tracking-tight text-slate-900 dark:text-white">StudentGPT<span className="text-indigo-500">.</span></span><span className="block text-[11px] font-medium text-slate-400">Your study workspace</span></span>
        </Link>
        <button onClick={closeSidebar} aria-label="Close navigation" className="p-2 text-slate-500 lg:hidden"><FaTimes /></button>
      </div>
      <div className="mt-10 px-3 text-[10px] font-bold uppercase tracking-[.2em] text-slate-400">Workspace</div>
      <nav aria-label="Main navigation" className="mt-3 flex flex-1 flex-col gap-1">
        {menu.map(({ name: label, icon: Icon, path }) => {
          const active = pathname === path;
          return <Link key={path} to={path} onClick={closeSidebar} aria-current={active ? "page" : undefined} className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-semibold transition-colors ${active ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-300" : "text-slate-500 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-white"}`}><Icon className="text-base" aria-hidden="true" />{label}</Link>;
        })}
      </nav>
      <div className="mt-8 border-t border-slate-100 pt-5 dark:border-slate-800">
        <div className="flex items-center gap-3 px-2"><span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-indigo-100 font-bold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-300">{name.charAt(0).toUpperCase()}</span><div className="min-w-0"><p className="truncate text-sm font-bold text-slate-900 dark:text-white">{name}</p><p className="truncate text-xs text-slate-400">{user.email || "Student account"}</p></div></div>
        <button onClick={() => { localStorage.removeItem("token"); localStorage.removeItem("user"); window.location.href = "/login"; }} className="mt-4 flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"><FaSignOutAlt aria-hidden="true" /> Logout</button>
      </div>
    </div>
  );
}

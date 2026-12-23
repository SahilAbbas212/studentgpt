import { useTheme } from "../context/ThemeContext";
import { FaMoon, FaSun } from "react-icons/fa";
import NotificationBell from "./NotificationBell";

export default function Navbar() {
  const { darkMode, toggleTheme } = useTheme();
  return <header className="relative z-40 flex min-h-[68px] items-center justify-between border-b border-slate-200 px-2 sm:px-6 dark:border-slate-800">
    <div><p className="text-sm font-semibold text-slate-800 dark:text-slate-100">Your workspace</p><p className="text-xs text-slate-400">Make progress, one step at a time.</p></div>
    <div className="flex items-center gap-2"><NotificationBell /><button type="button" aria-label="Toggle theme" title={darkMode ? "Switch to light mode" : "Switch to dark mode"} onClick={toggleTheme} className="flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800">{darkMode ? <FaSun /> : <FaMoon />}</button></div>
  </header>;
}

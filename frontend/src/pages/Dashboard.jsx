import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FaArrowRight, FaBookOpen, FaBrain, FaCalendarAlt, FaChartLine, FaClock, FaLayerGroup, FaRobot, FaStickyNote } from "react-icons/fa";
import DashboardLayout from "../layouts/DashboardLayout";
import API from "../api/axios";

const tools = [
  { title: "Smart notes", description: "Turn your material into clear, structured notes.", icon: FaStickyNote, path: "/notes", color: "bg-violet-50 text-violet-600 dark:bg-violet-500/15 dark:text-violet-300" },
  { title: "Practice quiz", description: "Put your understanding to the test.", icon: FaBookOpen, path: "/quiz", color: "bg-amber-50 text-amber-600 dark:bg-amber-500/15 dark:text-amber-300" },
  { title: "Flashcards", description: "Review important ideas, one card at a time.", icon: FaLayerGroup, path: "/flashcards", color: "bg-rose-50 text-rose-600 dark:bg-rose-500/15 dark:text-rose-300" },
  { title: "Study assistant", description: "Ask questions and explore difficult concepts.", icon: FaRobot, path: "/chatbot", color: "bg-sky-50 text-sky-600 dark:bg-sky-500/15 dark:text-sky-300" },
  { title: "Study planner", description: "Create a plan around your available time.", icon: FaCalendarAlt, path: "/timetable", color: "bg-emerald-50 text-emerald-600 dark:bg-emerald-500/15 dark:text-emerald-300" },
  { title: "Focus timer", description: "Set aside time for focused study.", icon: FaClock, path: "/pomodoro", color: "bg-indigo-50 text-indigo-600 dark:bg-indigo-500/15 dark:text-indigo-300" },
];

function getName() {
  try { const user = JSON.parse(localStorage.getItem("user") || "{}"); return user?.name?.trim().split(/\s+/)[0] || "there"; } catch { return "there"; }
}

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [status, setStatus] = useState("loading");
  useEffect(() => {
    let active = true;
    API.get("/analytics/").then(({ data }) => { if (active) { setStats(data); setStatus("ready"); } }).catch(() => { if (active) setStatus("error"); });
    return () => { active = false; };
  }, []);
  const greeting = new Date().getHours() < 12 ? "Good morning" : new Date().getHours() < 17 ? "Good afternoon" : "Good evening";
  const metrics = [
    { label: "Study time", value: `${stats?.total_hours ?? 0}h`, icon: FaClock, detail: "Total recorded" },
    { label: "Quizzes completed", value: stats?.total_quizzes ?? 0, icon: FaBookOpen, detail: "Practice sessions" },
    { label: "Average score", value: `${stats?.avg_score ?? 0}%`, icon: FaChartLine, detail: "Across your quizzes" },
    { label: "Subjects", value: stats?.subject_data?.length ?? 0, icon: FaBrain, detail: "Tracked subjects" },
  ];
  return <DashboardLayout><div className="mx-auto max-w-[1400px] px-4 py-7 sm:px-8 lg:px-10 lg:py-10">
    <section className="relative overflow-hidden rounded-[28px] bg-[#171e49] px-6 py-9 text-white sm:px-10 sm:py-12">
      <div aria-hidden="true" className="pointer-events-none absolute -right-16 -top-28 h-80 w-80 rounded-full border-[45px] border-indigo-400/10" /><div aria-hidden="true" className="pointer-events-none absolute -bottom-32 right-24 h-72 w-72 rounded-full bg-indigo-500/20 blur-3xl" />
      <div className="relative max-w-2xl"><p className="mb-4 text-xs font-bold uppercase tracking-[.2em] text-indigo-200">Your space to learn</p><h1 className="text-3xl font-bold tracking-tight sm:text-5xl">{greeting}, {getName()}.</h1><p className="mt-4 max-w-lg text-sm leading-7 text-indigo-100/80 sm:text-base">A little progress adds up. Pick up where you left off, explore an idea, or make a plan for your next study session.</p><div className="mt-7 flex flex-wrap gap-3"><Link to="/notes" className="inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-bold text-indigo-950 transition hover:bg-indigo-50">Start with notes <FaArrowRight aria-hidden="true" /></Link><Link to="/timetable" className="inline-flex items-center rounded-xl border border-white/25 px-5 py-3 text-sm font-semibold text-white hover:bg-white/10">Plan my study</Link></div></div>
    </section>
    <section className="mt-9" aria-labelledby="progress-heading"><div className="mb-4 flex flex-wrap items-end justify-between gap-2"><div><p className="text-xs font-bold uppercase tracking-[.18em] text-indigo-500">Your progress</p><h2 id="progress-heading" className="mt-1 text-xl font-bold tracking-tight text-slate-900 dark:text-white">The bigger picture</h2></div><Link to="/analytics" className="text-sm font-semibold text-indigo-600 hover:underline dark:text-indigo-300">View analytics →</Link></div>
      {status === "error" && <p role="status" className="mb-3 rounded-xl bg-amber-50 px-4 py-3 text-sm text-amber-800 dark:bg-amber-900/30 dark:text-amber-200">Your analytics could not be loaded. Refresh the page to try again.</p>}
      <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">{metrics.map(({label,value,icon:Icon,detail}) => <div key={label} className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-5 dark:border-slate-800 dark:bg-slate-950"><div className="flex items-center justify-between gap-2"><p className="text-xs font-semibold text-slate-500 sm:text-sm dark:text-slate-400">{label}</p><Icon className="text-indigo-400" aria-hidden="true" /></div><p className="mt-4 text-2xl font-bold tracking-tight text-slate-900 dark:text-white">{status === "loading" ? "…" : status === "error" ? "—" : value}</p><p className="mt-1 text-xs text-slate-400">{detail}</p></div>)}</div>
    </section>
    <section className="mt-10" aria-labelledby="tools-heading"><div className="mb-5"><p className="text-xs font-bold uppercase tracking-[.18em] text-indigo-500">Made for your studies</p><h2 id="tools-heading" className="mt-1 text-xl font-bold tracking-tight text-slate-900 dark:text-white">Quick Actions</h2><p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Everything you need to move from learning to understanding.</p></div><div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{tools.map(({title,description,icon:Icon,path,color}) => <Link key={path} to={path} className="group rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-lg hover:shadow-indigo-950/5 dark:border-slate-800 dark:bg-slate-950 dark:hover:border-indigo-500/40"><div className="flex items-center justify-between"><span className={`flex h-11 w-11 items-center justify-center rounded-xl ${color}`}><Icon aria-hidden="true" /></span><FaArrowRight className="text-xs text-slate-300 transition group-hover:translate-x-1 group-hover:text-indigo-500" aria-hidden="true" /></div><h3 className="mt-5 font-bold text-slate-900 dark:text-white">{title}</h3><p className="mt-1 text-sm leading-6 text-slate-500 dark:text-slate-400">{description}</p></Link>)}</div></section>
    <p className="mt-8 text-xs leading-5 text-slate-400">AI-generated content can make mistakes. Review important information against your course materials.</p>
  </div></DashboardLayout>;
}

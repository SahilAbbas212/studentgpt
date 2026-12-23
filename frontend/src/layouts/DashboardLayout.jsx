import { useState } from "react";
import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";
import { FaBars } from "react-icons/fa";

export default function DashboardLayout({ children }) {
  const [open, setOpen] = useState(false);
  return <div className="flex min-h-screen bg-[#f7f8fc] dark:bg-slate-900">
    {open && <button aria-label="Close navigation" className="fixed inset-0 z-[60] bg-slate-950/60 lg:hidden" onClick={() => setOpen(false)} />}
    <aside className={open ? "fixed inset-y-0 left-0 z-[70] overflow-y-auto" : "hidden lg:block"}><Sidebar closeSidebar={() => setOpen(false)} /></aside>
    <main className="min-w-0 flex-1 overflow-x-clip"><div className="flex items-center"><button className="ml-3 rounded-lg p-3 text-indigo-600 lg:hidden" aria-label="Open navigation" aria-expanded={open} onClick={() => setOpen(true)}><FaBars /></button><div className="min-w-0 flex-1"><Navbar /></div></div>{children}</main>
  </div>;
}

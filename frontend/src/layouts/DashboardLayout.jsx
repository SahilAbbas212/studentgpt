import { useState } from "react";
import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";
import { FaBars } from "react-icons/fa";

export default function DashboardLayout({ children }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="flex">
      {open && <button aria-label="Close navigation" className="fixed inset-0 z-[60] bg-black/60 lg:hidden" onClick={() => setOpen(false)} />}
      <aside className={open ? "fixed inset-y-0 left-0 z-[70] overflow-y-auto bg-slate-950" : "hidden lg:block"}>
        <Sidebar closeSidebar={() => setOpen(false)} />
      </aside>
      <main className="flex-1 min-w-0 p-2 sm:p-5 overflow-x-clip">
        <div className="flex items-center gap-2">
          <button className="p-3 text-cyan-500 lg:hidden" aria-label="Open navigation" onClick={() => setOpen(true)}><FaBars /></button>
          <div className="flex-1 min-w-0"><Navbar /></div>
        </div>
        <div className="mt-5">{children}</div>
      </main>
    </div>
  );
}

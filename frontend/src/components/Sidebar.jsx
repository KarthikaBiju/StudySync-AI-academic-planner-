import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Calendar,
  Sparkles,
  BookOpen,
  CheckSquare,
  GraduationCap,
  RotateCcw,
  BarChart3,
  Bot,
  Bell,
  User,
  Settings,
  LogOut,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const NAV_ITEMS = [
  { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { name: 'Calendar Schedule', path: '/calendar', icon: Calendar },
  { name: 'Optimizer Engine', path: '/timetable-generator', icon: Sparkles },
  { name: 'Subjects & Topics', path: '/subjects', icon: BookOpen },
  { name: 'Assignments & Tasks', path: '/assignments', icon: CheckSquare },
  { name: 'Exam Planner', path: '/examinations', icon: GraduationCap },
  { name: 'Revision Planner', path: '/revisions', icon: RotateCcw },
  { name: 'Study Analytics', path: '/analytics', icon: BarChart3 },
  { name: 'AI Study Assistant', path: '/assistant', icon: Bot },
  { name: 'Notifications', path: '/notifications', icon: Bell },
  { name: 'Academic Profile', path: '/profile', icon: User },
  { name: 'Settings', path: '/settings', icon: Settings },
];

export default function Sidebar({ mobileOpen = false, onCloseMobile = () => {} }) {
  const { logout, profile } = useAuth();

  const content = (
    <aside className="w-64 h-full bg-white dark:bg-navy-900 border-r border-slate-200 dark:border-slate-800 flex flex-col justify-between shrink-0 select-none">
      <div>
        {/* Brand Logo */}
        <div className="h-16 flex items-center justify-between px-6 border-b border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-brand-violet to-brand-cyan flex items-center justify-center text-white shadow-md shadow-violet-500/20">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <div>
              <span className="font-bold text-lg bg-gradient-to-r from-violet-600 to-cyan-500 bg-clip-text text-transparent">
                StudySync AI
              </span>
              <span className="block text-[10px] uppercase font-semibold text-slate-400 tracking-wider">
                Optimization Platform
              </span>
            </div>
          </div>
          <button
            onClick={onCloseMobile}
            className="md:hidden p-1.5 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-800"
            aria-label="Close navigation menu"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Navigation Links */}
        <nav className="p-3 space-y-1 overflow-y-auto max-h-[calc(100vh-140px)]">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={onCloseMobile}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                    isActive
                      ? 'bg-violet-50 dark:bg-violet-950/60 text-violet-600 dark:text-violet-400 border border-violet-200 dark:border-violet-900/50'
                      : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800/60 hover:text-slate-900 dark:hover:text-slate-200'
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.name}</span>
              </NavLink>
            );
          })}
        </nav>
      </div>

      {/* User Footer */}
      <div className="p-4 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between bg-slate-50/50 dark:bg-navy-950/40">
        <div className="flex items-center gap-3 overflow-hidden">
          <div className="w-8 h-8 rounded-full bg-violet-600/20 text-violet-500 flex items-center justify-center font-bold text-xs shrink-0">
            {profile?.name ? profile.name.charAt(0).toUpperCase() : 'S'}
          </div>
          <div className="truncate">
            <p className="text-xs font-semibold text-slate-900 dark:text-slate-200 truncate">
              {profile?.name || 'Student'}
            </p>
            <p className="text-[11px] text-slate-500 truncate">
              {profile?.course || 'Academic Plan'}
            </p>
          </div>
        </div>
        <button
          onClick={logout}
          title="Sign out"
          className="text-slate-400 hover:text-red-500 p-1.5 rounded-lg hover:bg-red-50 dark:hover:bg-red-950/30 transition-colors"
        >
          <LogOut className="w-4 h-4" />
        </button>
      </div>
    </aside>
  );

  return (
    <>
      <div className="hidden md:flex h-full shrink-0">{content}</div>
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div className="fixed inset-0 bg-black/60 backdrop-blur-sm" onClick={onCloseMobile} />
          <div className="relative z-10 h-full">{content}</div>
        </div>
      )}
    </>
  );
}

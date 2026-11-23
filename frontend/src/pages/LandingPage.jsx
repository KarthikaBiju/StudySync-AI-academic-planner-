import React from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  Calendar,
  RotateCcw,
  CheckCircle2,
  Clock,
  ShieldCheck,
  Brain,
  ArrowRight,
  BarChart,
  Bot,
} from 'lucide-react';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-50 dark:bg-navy-950 text-slate-900 dark:text-slate-100 selection:bg-violet-500 selection:text-white">
      {/* Navigation */}
      <nav className="border-b border-slate-200 dark:border-slate-800/80 bg-white/70 dark:bg-navy-950/70 backdrop-blur-md sticky top-0 z-40 px-6 lg:px-12 h-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-brand-violet to-brand-cyan flex items-center justify-center text-white shadow-md">
            <Sparkles className="w-4 h-4" />
          </div>
          <span className="font-bold text-lg tracking-tight bg-gradient-to-r from-violet-600 to-cyan-500 bg-clip-text text-transparent">
            StudySync AI
          </span>
        </div>
        <div className="flex items-center gap-4">
          <Link
            to="/auth"
            className="text-sm font-semibold text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white transition-colors"
          >
            Sign In
          </Link>
          <Link
            to="/auth"
            className="px-4 py-2 rounded-xl text-sm font-bold bg-violet-600 hover:bg-violet-500 text-white shadow-md shadow-violet-500/20 transition-all"
          >
            Get Started
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="px-6 lg:px-12 py-20 max-w-6xl mx-auto text-center space-y-8">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold bg-violet-500/10 text-violet-600 dark:text-violet-400 border border-violet-500/20">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Google OR-Tools CP-SAT + Adaptive Rescheduling</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 dark:text-white max-w-4xl mx-auto leading-tight">
          Intelligent Academic Planning & <br />
          <span className="bg-gradient-to-r from-violet-600 via-indigo-500 to-cyan-400 bg-clip-text text-transparent">
            Adaptive Study Optimization
          </span>
        </h1>

        <p className="text-lg sm:text-xl text-slate-600 dark:text-slate-300 max-w-2xl mx-auto leading-relaxed">
          Stop struggling with static timetables. StudySync AI balances college hours, exam urgency, assignments, and spaced repetition—adapting instantly when life disrupts your study plan.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
          <Link
            to="/auth"
            className="w-full sm:w-auto px-8 py-3.5 rounded-xl font-bold bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-500 hover:to-indigo-500 text-white shadow-xl shadow-violet-500/25 transition-all flex items-center justify-center gap-2 text-base"
          >
            <span>Launch Your Academic Workspace</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
          <a
            href="#features"
            className="w-full sm:w-auto px-8 py-3.5 rounded-xl font-semibold bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-navy-850 text-slate-700 dark:text-slate-200 transition-all text-base"
          >
            Explore System Architecture
          </a>
        </div>
      </section>

      {/* Core Feature Pillars */}
      <section id="features" className="px-6 lg:px-12 py-16 max-w-6xl mx-auto">
        <div className="text-center mb-12">
          <h2 className="text-xs uppercase font-bold text-violet-500 tracking-wider">
            Engineered For Higher Education
          </h2>
          <p className="text-2xl sm:text-3xl font-bold text-slate-900 dark:text-white mt-1">
            Built on Rigorous Optimization, Not Hardcoded Promises
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-6 rounded-2xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
            <div className="w-10 h-10 rounded-xl bg-violet-500/10 text-violet-500 flex items-center justify-center">
              <Calendar className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-lg text-slate-900 dark:text-white">
              CP-SAT Timetable Optimizer
            </h3>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Solves constraint satisfaction over 30-min discrete slots. Eliminates overlaps, respects college lectures, enforces healthy breaks, and levels daily workloads.
            </p>
          </div>

          <div className="p-6 rounded-2xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
            <div className="w-10 h-10 rounded-xl bg-cyan-500/10 text-cyan-500 flex items-center justify-center">
              <RotateCcw className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-lg text-slate-900 dark:text-white">
              Adaptive Rescheduling Engine
            </h3>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              When a session is missed or an urgent assignment arrives, re-solves the affected window with stability regularisation to minimize schedule churn.
            </p>
          </div>

          <div className="p-6 rounded-2xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
            <div className="w-10 h-10 rounded-xl bg-emerald-500/10 text-emerald-500 flex items-center justify-center">
              <Brain className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-lg text-slate-900 dark:text-white">
              SM-2 Spaced Repetition
            </h3>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Tracks topic retention using 5 student-reported understanding ratings. Automatically injects revision sessions at mathematically optimal memory intervals.
            </p>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 dark:border-slate-800 py-8 px-6 text-center text-xs text-slate-500">
        <p>StudySync AI — Intelligent Academic Planning and Adaptive Study Optimization Platform</p>
      </footer>
    </div>
  );
}

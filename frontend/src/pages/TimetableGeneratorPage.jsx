import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  Calendar,
  Settings,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  ShieldAlert,
  BarChart2,
  Clock,
} from 'lucide-react';
import { timetableApi } from '../api/client';

export default function TimetableGeneratorPage() {
  const navigate = useNavigate();
  const [params, setParams] = useState({
    name: '',
    week_start: new Date().toISOString().split('T')[0],
    days_ahead: 7,
    include_revisions: true,
    include_assignments: true,
  });

  const [timetables, setTimetables] = useState([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    loadTimetables();
  }, []);

  const loadTimetables = async () => {
    try {
      const res = await timetableApi.list();
      setTimetables(res.data);
    } catch (err) {
      console.error('Error fetching timetables:', err);
    }
  };

  const handleGenerate = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await timetableApi.generate({
        ...params,
        days_ahead: Number(params.days_ahead),
      });
      setResult(res.data);
      loadTimetables();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to solve timetable optimization problem.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-8 space-y-8 max-w-5xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white">
          Intelligent Timetable Optimizer
        </h2>
        <p className="text-sm text-slate-500">
          Powered by Google OR-Tools CP-SAT exact constraint satisfaction and multi-objective optimization.
        </p>
      </div>

      {/* Generator Configuration Form */}
      <form onSubmit={handleGenerate} className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-6">
        <div className="flex items-center gap-2 pb-4 border-b border-slate-200 dark:border-slate-800">
          <Settings className="w-5 h-5 text-violet-500" />
          <h3 className="font-bold text-base text-slate-900 dark:text-white">
            Optimization Parameters
          </h3>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
              Timetable Title
            </label>
            <input
              type="text"
              placeholder="e.g. Week 8 Sprint"
              value={params.name}
              onChange={(e) => setParams({ ...params, name: e.target.value })}
              className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
              Week Start Date
            </label>
            <input
              type="date"
              required
              value={params.week_start}
              onChange={(e) => setParams({ ...params, week_start: e.target.value })}
              className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
              Planning Horizon (Days)
            </label>
            <input
              type="number"
              min="1"
              max="28"
              value={params.days_ahead}
              onChange={(e) => setParams({ ...params, days_ahead: e.target.value })}
              className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
          <label className="flex items-center gap-3 p-3.5 rounded-2xl bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={params.include_revisions}
              onChange={(e) => setParams({ ...params, include_revisions: e.target.checked })}
              className="w-4 h-4 text-violet-600 rounded"
            />
            <div className="text-xs">
              <span className="font-bold text-slate-900 dark:text-white block">
                Include Spaced Repetition Revisions
              </span>
              <span className="text-slate-500">
                Pulls topics due according to SM-2 retention intervals.
              </span>
            </div>
          </label>

          <label className="flex items-center gap-3 p-3.5 rounded-2xl bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={params.include_assignments}
              onChange={(e) => setParams({ ...params, include_assignments: e.target.checked })}
              className="w-4 h-4 text-violet-600 rounded"
            />
            <div className="text-xs">
              <span className="font-bold text-slate-900 dark:text-white block">
                Include Pending Assignment Deadlines
              </span>
              <span className="text-slate-500">
                Reserves dedicated blocks before task submission deadlines.
              </span>
            </div>
          </label>
        </div>

        {error && (
          <div className="p-4 rounded-xl bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900/40 text-red-700 dark:text-red-300 text-sm flex gap-3">
            <AlertTriangle className="w-5 h-5 text-red-500 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="pt-2 flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="px-6 py-3 rounded-xl font-bold bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-500 hover:to-indigo-500 text-white shadow-lg shadow-violet-500/25 transition-all flex items-center gap-2 text-sm"
          >
            <Sparkles className="w-4 h-4" />
            <span>{loading ? 'Solving CP-SAT Constraints...' : 'Generate Optimized Timetable'}</span>
          </button>
        </div>
      </form>

      {/* Solver Result Feedback */}
      {result && (
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-500" />
              <h3 className="font-bold text-lg text-slate-900 dark:text-white">
                Optimization Solution: {result.solver_status}
              </h3>
            </div>
            <button
              onClick={() => navigate('/calendar')}
              className="px-4 py-2 rounded-xl text-xs font-bold bg-violet-600 hover:bg-violet-500 text-white shadow-md transition-all flex items-center gap-1.5"
            >
              <span>View in Calendar</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-navy-800">
              <span className="text-slate-400 block mb-0.5">Feasibility Rate</span>
              <span className="text-lg font-extrabold text-emerald-500">
                {(result.feasibility_rate * 100).toFixed(1)}%
              </span>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-navy-800">
              <span className="text-slate-400 block mb-0.5">Workload Balance (Std Dev)</span>
              <span className="text-lg font-extrabold text-slate-900 dark:text-white">
                {result.workload_balance_std} hrs/day
              </span>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-navy-800">
              <span className="text-slate-400 block mb-0.5">Generated Sessions</span>
              <span className="text-lg font-extrabold text-violet-500">
                {result.timetable?.session_count || 0}
              </span>
            </div>
          </div>

          {result.infeasibility_reasons && result.infeasibility_reasons.length > 0 && (
            <div className="p-4 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900/40 text-amber-800 dark:text-amber-300 text-xs space-y-1">
              <p className="font-bold">Solver Diagnostic Notes:</p>
              {result.infeasibility_reasons.map((r, i) => (
                <p key={i}>• {r}</p>
              ))}
            </div>
          )}
        </div>
      )}

      {/* History of Timetables */}
      <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <h3 className="font-bold text-base text-slate-900 dark:text-white">
          Saved Timetable Plans
        </h3>

        <div className="space-y-2">
          {timetables.map((t) => (
            <div
              key={t.id}
              className="p-4 rounded-xl bg-slate-50 dark:bg-navy-800/60 border border-slate-200 dark:border-slate-700/60 flex items-center justify-between text-sm"
            >
              <div>
                <span className="font-bold text-slate-900 dark:text-white block">
                  {t.name}
                </span>
                <span className="text-xs text-slate-400">
                  Week of {t.week_start} • {t.session_count} study sessions • Solver: {t.solver_status}
                </span>
              </div>
              <button
                onClick={() => navigate('/calendar')}
                className="text-xs font-semibold text-violet-600 dark:text-violet-400 hover:underline"
              >
                Inspect Schedule
              </button>
            </div>
          ))}
          {timetables.length === 0 && (
            <p className="text-xs text-slate-400 italic">No previous timetables generated yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}

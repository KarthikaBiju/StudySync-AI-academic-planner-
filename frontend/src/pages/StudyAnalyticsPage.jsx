import React, { useEffect, useState } from 'react';
import {
  BarChart3,
  TrendingUp,
  Clock,
  CheckCircle2,
  AlertTriangle,
  Award,
  BookOpen,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
  LineChart,
  Line,
} from 'recharts';
import { analyticsApi } from '../api/client';

export default function StudyAnalyticsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsApi.getDashboard()
      .then((res) => setData(res.data))
      .catch((err) => console.error('Error fetching analytics:', err))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="p-8 flex items-center justify-center min-h-[60vh]">
        <span className="text-sm text-slate-500">Calculating productivity analytics from database...</span>
      </div>
    );
  }

  const daily = data?.daily_distribution || [];
  const subjects = data?.subject_distribution || [];
  const sessionMetrics = data?.session_metrics || {};
  const assignmentMetrics = data?.assignment_metrics || {};
  const revisionMetrics = data?.revision_metrics || {};

  const COLORS = ['#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ec4899', '#6366f1'];

  const sessionStatusData = [
    { name: 'Completed', value: sessionMetrics.completed || 0, color: '#10b981' },
    { name: 'Missed', value: sessionMetrics.missed || 0, color: '#f59e0b' },
    { name: 'Planned', value: sessionMetrics.planned || 0, color: '#8b5cf6' },
  ].filter((d) => d.value > 0);

  return (
    <div className="p-8 space-y-8 max-w-6xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <BarChart3 className="w-6 h-6 text-cyan-500" />
          <span>Academic Productivity Analytics</span>
        </h2>
        <p className="text-xs text-slate-500">
          Telemetry derived strictly from your database records, study session status updates, and logged focus intervals.
        </p>
      </div>

      {/* Top 4 KPI Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
          <span className="text-xs uppercase font-bold text-slate-400">Total Study Time</span>
          <p className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {data?.total_study_hours || 0} <span className="text-sm font-semibold text-slate-400">hrs</span>
          </p>
          <span className="text-xs text-slate-500 block">
            {data?.weekly_study_hours || 0} hrs recorded this week
          </span>
        </div>

        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
          <span className="text-xs uppercase font-bold text-slate-400">Session Completion</span>
          <p className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {sessionMetrics.completion_rate || 0}%
          </p>
          <span className="text-xs text-slate-500 block">
            {sessionMetrics.completed || 0} completed / {sessionMetrics.missed || 0} missed
          </span>
        </div>

        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
          <span className="text-xs uppercase font-bold text-slate-400">Assignment Clearance</span>
          <p className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {assignmentMetrics.completion_rate || 0}%
          </p>
          <span className="text-xs text-slate-500 block">
            {assignmentMetrics.completed || 0} of {assignmentMetrics.total || 0} coursework tasks submitted
          </span>
        </div>

        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
          <span className="text-xs uppercase font-bold text-slate-400">Consistency Score</span>
          <p className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {data?.consistency_score || 0}%
          </p>
          <span className="text-xs text-slate-500 block">
            Active on {data?.active_days_this_week || 0} days this week
          </span>
        </div>
      </div>

      {/* Planned vs Actual Daily Hours */}
      <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <div>
          <h3 className="font-bold text-base text-slate-900 dark:text-white">
            Weekly Study Workload: Planned vs. Actual
          </h3>
          <p className="text-xs text-slate-500">
            Compare CP-SAT optimizer scheduled targets against verified study completions.
          </p>
        </div>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={daily} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} opacity={0.15} />
              <XAxis dataKey="day" stroke="#94a3b8" fontSize={12} tickLine={false} />
              <YAxis stroke="#94a3b8" fontSize={12} tickLine={false} unit="h" />
              <Tooltip
                contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '12px', color: '#fff', fontSize: '12px' }}
              />
              <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
              <Bar dataKey="planned_hours" name="Planned Hours" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="actual_hours" name="Actual Studied Hours" fill="#06b6d4" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Subject Distribution & Session Health */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Subject Breakdown Bar Chart */}
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <div>
            <h3 className="font-bold text-base text-slate-900 dark:text-white">
              Subject Focus Distribution (Hours)
            </h3>
            <p className="text-xs text-slate-500">Actual study hours invested across courses</p>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={subjects}
                layout="vertical"
                margin={{ top: 10, right: 10, left: 30, bottom: 0 }}
              >
                <CartesianGrid strokeDasharray="3 3" horizontal={false} opacity={0.15} />
                <XAxis type="number" stroke="#94a3b8" fontSize={12} unit="h" />
                <YAxis dataKey="subject_name" type="category" stroke="#94a3b8" fontSize={12} tickLine={false} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '12px', color: '#fff', fontSize: '12px' }}
                />
                <Bar dataKey="studied_hours" name="Studied Hours" fill="#6366f1" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Sessions Status Pie */}
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4 flex flex-col justify-between">
          <div>
            <h3 className="font-bold text-base text-slate-900 dark:text-white">
              Study Session Execution Health
            </h3>
            <p className="text-xs text-slate-500">Planned vs Completed vs Missed sessions breakdown</p>
          </div>

          <div className="h-56 w-full">
            {sessionStatusData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={sessionStatusData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={85}
                    paddingAngle={4}
                  >
                    {sessionStatusData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '12px', color: '#fff', fontSize: '12px' }}
                  />
                  <Legend wrapperStyle={{ fontSize: '12px' }} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-xs text-slate-400">
                Generate a timetable to inspect session execution health.
              </div>
            )}
          </div>

          <div className="p-3.5 rounded-2xl bg-slate-50 dark:bg-navy-800 text-xs flex justify-around text-slate-500">
            <span>Completed: <strong className="text-emerald-500">{sessionMetrics.completed || 0}</strong></span>
            <span>Missed: <strong className="text-amber-500">{sessionMetrics.missed || 0}</strong></span>
            <span>Pending: <strong className="text-violet-500">{sessionMetrics.planned || 0}</strong></span>
          </div>
        </div>
      </div>
    </div>
  );
}

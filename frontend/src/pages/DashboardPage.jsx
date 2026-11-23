import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Clock,
  Calendar,
  CheckCircle2,
  AlertTriangle,
  RotateCcw,
  Sparkles,
  ArrowRight,
  TrendingUp,
  BookOpen,
  Award,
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
} from 'recharts';
import { analyticsApi, timetableApi, logsApi } from '../api/client';

export default function DashboardPage({ onOpenReschedule }) {
  const [analytics, setAnalytics] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [upcomingSessions, setUpcomingSessions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const [statsRes, recRes, ttRes] = await Promise.all([
        analyticsApi.getDashboard(),
        analyticsApi.getRecommendations(),
        timetableApi.getActive(),
      ]);

      setAnalytics(statsRes.data);
      setRecommendations(recRes.data);

      const now = new Date();
      const future = (ttRes.data.sessions || [])
        .filter((s) => new Date(s.start_at) >= now)
        .slice(0, 4);
      setUpcomingSessions(future);
    } catch (err) {
      console.error('Failed to load dashboard metrics:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleMarkComplete = async (sessionId) => {
    try {
      await timetableApi.updateSession(sessionId, { status: 'completed' });
      fetchDashboardData();
    } catch (err) {
      console.error('Error completing session:', err);
    }
  };

  if (loading) {
    return (
      <div className="p-8 flex items-center justify-center min-h-[60vh]">
        <div className="text-center space-y-3">
          <Sparkles className="w-8 h-8 text-violet-500 animate-spin mx-auto" />
          <p className="text-sm font-semibold text-slate-500">Loading academic telemetry...</p>
        </div>
      </div>
    );
  }

  const sessionMetrics = analytics?.session_metrics || {};
  const assignmentMetrics = analytics?.assignment_metrics || {};
  const dailyData = analytics?.daily_distribution || [];
  const subjectData = (analytics?.subject_distribution || []).filter((s) => s.studied_hours > 0 || s.planned_sessions > 0);

  const COLORS = ['#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ec4899', '#6366f1'];

  return (
    <div className="p-8 space-y-8 max-w-7xl mx-auto">
      {/* Top Banner Recommendation */}
      {recommendations?.what_to_study_next && (
        <div className="p-6 rounded-3xl bg-gradient-to-r from-violet-600 via-indigo-600 to-brand-violet text-white shadow-xl shadow-violet-500/15 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-white/20 text-white backdrop-blur-md">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Recommended Next Focus</span>
            </div>
            <h2 className="text-xl font-extrabold">{recommendations.what_to_study_next.title}</h2>
            <p className="text-sm text-violet-100">{recommendations.what_to_study_next.reason}</p>
          </div>
          <Link
            to="/calendar"
            className="px-5 py-2.5 rounded-xl text-sm font-bold bg-white text-violet-700 hover:bg-violet-50 shadow-md transition-all shrink-0 flex items-center gap-2"
          >
            <span>Open Session Slot</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      )}

      {/* KPI Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {/* Total Study Hours */}
        <div className="p-6 rounded-2xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs uppercase font-bold tracking-wider">Total Studied</span>
            <Clock className="w-4 h-4 text-violet-500" />
          </div>
          <p className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {analytics?.total_study_hours || 0} <span className="text-sm font-semibold text-slate-400">hrs</span>
          </p>
          <p className="text-xs text-slate-500">
            {analytics?.weekly_study_hours || 0} hrs logged this week
          </p>
        </div>

        {/* Sessions Completion Rate */}
        <div className="p-6 rounded-2xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs uppercase font-bold tracking-wider">Session Success</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-500" />
          </div>
          <p className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {sessionMetrics.completion_rate || 0}%
          </p>
          <div className="flex items-center gap-3 text-xs text-slate-500">
            <span className="text-emerald-500 font-semibold">{sessionMetrics.completed || 0} completed</span>
            <span>•</span>
            <span className="text-amber-500 font-semibold">{sessionMetrics.missed || 0} missed</span>
          </div>
        </div>

        {/* Assignment Progress */}
        <div className="p-6 rounded-2xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs uppercase font-bold tracking-wider">Assignments</span>
            <BookOpen className="w-4 h-4 text-cyan-500" />
          </div>
          <p className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {assignmentMetrics.completion_rate || 0}%
          </p>
          <p className="text-xs text-slate-500">
            {assignmentMetrics.completed || 0} of {assignmentMetrics.total || 0} tasks submitted
          </p>
        </div>

        {/* Consistency Score */}
        <div className="p-6 rounded-2xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-2">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs uppercase font-bold tracking-wider">Study Consistency</span>
            <Award className="w-4 h-4 text-indigo-500" />
          </div>
          <p className="text-3xl font-extrabold text-slate-900 dark:text-white">
            {analytics?.consistency_score || 0}%
          </p>
          <p className="text-xs text-slate-500">
            {analytics?.active_days_this_week || 0} active study days this week
          </p>
        </div>
      </div>

      {/* Charts Section: Planned vs Actual & Subject Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Planned vs Actual Daily Hours */}
        <div className="lg:col-span-2 p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-bold text-base text-slate-900 dark:text-white">
                Planned vs Actual Study Hours (Weekly Telemetry)
              </h3>
              <p className="text-xs text-slate-500">Calculated directly from CP-SAT planned sessions and logged study hours</p>
            </div>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dailyData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} opacity={0.15} />
                <XAxis dataKey="day" stroke="#94a3b8" fontSize={12} tickLine={false} />
                <YAxis stroke="#94a3b8" fontSize={12} tickLine={false} unit="h" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '12px', color: '#fff', fontSize: '12px' }}
                />
                <Bar dataKey="planned_hours" name="Planned" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="actual_hours" name="Actual Studied" fill="#06b6d4" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Subject-Wise Time Allocation */}
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4 flex flex-col justify-between">
          <div>
            <h3 className="font-bold text-base text-slate-900 dark:text-white">
              Subject Focus Breakdown
            </h3>
            <p className="text-xs text-slate-500">Distribution across active subjects</p>
          </div>
          <div className="h-52 w-full">
            {subjectData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={subjectData}
                    dataKey="studied_hours"
                    nameKey="subject_name"
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={75}
                    paddingAngle={4}
                  >
                    {subjectData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color || COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '12px', color: '#fff', fontSize: '12px' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-xs text-slate-400">
                Log study sessions to populate subject distribution.
              </div>
            )}
          </div>
          <div className="text-xs text-slate-500 space-y-1">
            {subjectData.slice(0, 3).map((s, idx) => (
              <div key={idx} className="flex items-center justify-between">
                <span className="truncate">{s.subject_name}</span>
                <span className="font-semibold text-slate-800 dark:text-slate-200">{s.studied_hours} hrs</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Upcoming Sessions Queue */}
      <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-bold text-base text-slate-900 dark:text-white">
              Upcoming Study Sessions
            </h3>
            <p className="text-xs text-slate-500">Next scheduled sessions from your active timetable</p>
          </div>
          <Link to="/calendar" className="text-xs font-bold text-violet-600 hover:text-violet-500">
            View All in Calendar →
          </Link>
        </div>

        {upcomingSessions.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {upcomingSessions.map((s) => (
              <div
                key={s.id}
                className="p-4 rounded-2xl bg-slate-50 dark:bg-navy-800/60 border border-slate-200 dark:border-slate-700/60 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <span
                    className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-md"
                    style={{ backgroundColor: `${s.subject_color}20`, color: s.subject_color }}
                  >
                    {s.session_type}
                  </span>
                  <span className="text-xs text-slate-400">
                    {new Date(s.start_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
                <div>
                  <h4 className="font-bold text-sm text-slate-900 dark:text-white truncate">
                    {s.subject_name}
                  </h4>
                  <p className="text-xs text-slate-500 truncate">
                    {s.topic_name || s.assignment_title || 'General Chapter Study'}
                  </p>
                </div>
                <div className="flex items-center justify-between pt-1 border-t border-slate-200 dark:border-slate-700/40 text-xs">
                  <span className="text-slate-400">{s.duration_minutes} mins</span>
                  <button
                    onClick={() => handleMarkComplete(s.id)}
                    className="font-semibold text-emerald-600 dark:text-emerald-400 hover:underline"
                  >
                    Mark Done
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="py-8 text-center text-sm text-slate-400">
            No upcoming sessions scheduled. Visit the{' '}
            <Link to="/timetable-generator" className="text-violet-500 underline font-medium">
              Timetable Generator
            </Link>{' '}
            to create your weekly schedule.
          </div>
        )}
      </div>
    </div>
  );
}

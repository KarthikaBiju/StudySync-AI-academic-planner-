import React, { useState, useEffect } from 'react';
import {
  Calendar as CalendarIcon,
  ChevronLeft,
  ChevronRight,
  Clock,
  CheckCircle2,
  XCircle,
  RefreshCw,
  Sparkles,
  Info,
} from 'lucide-react';
import { timetableApi } from '../api/client';

const HOURS = Array.from({ length: 16 }, (_, i) => i + 7); // 07:00 to 22:00
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

export default function CalendarViewPage({ onOpenReschedule, onSelectSessionForReschedule }) {
  const [view, setView] = useState('week'); // 'day', 'week', 'month'
  const [currentDate, setCurrentDate] = useState(new Date());
  const [sessions, setSessions] = useState([]);
  const [selectedSession, setSelectedSession] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSessions();
  }, [currentDate]);

  const fetchSessions = async () => {
    setLoading(true);
    try {
      const res = await timetableApi.getActive();
      setSessions(res.data.sessions || []);
    } catch (err) {
      console.error('Error fetching calendar sessions:', err);
    } finally {
      setLoading(false);
    }
  };

  const getWeekDays = () => {
    const curr = new Date(currentDate);
    const firstDay = curr.getDate() - (curr.getDay() === 0 ? 6 : curr.getDay() - 1);
    const week = [];
    for (let i = 0; i < 7; i++) {
      const day = new Date(curr.setDate(firstDay + i));
      week.push(day);
    }
    return week;
  };

  const weekDays = getWeekDays();

  const handlePrev = () => {
    const next = new Date(currentDate);
    next.setDate(next.getDate() - (view === 'day' ? 1 : 7));
    setCurrentDate(next);
  };

  const handleNext = () => {
    const next = new Date(currentDate);
    next.setDate(next.getDate() + (view === 'day' ? 1 : 7));
    setCurrentDate(next);
  };

  const handleStatusChange = async (sessionId, status) => {
    try {
      await timetableApi.updateSession(sessionId, { status });
      setSelectedSession(null);
      fetchSessions();
    } catch (err) {
      console.error('Error updating status:', err);
    }
  };

  const handleTriggerReschedule = (session) => {
    setSelectedSession(null);
    if (onSelectSessionForReschedule) {
      onSelectSessionForReschedule(session.id);
    }
    if (onOpenReschedule) {
      onOpenReschedule();
    }
  };

  return (
    <div className="p-8 space-y-6 max-w-7xl mx-auto flex flex-col h-[calc(100vh-4rem)]">
      {/* Top Controls Bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shrink-0">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <CalendarIcon className="w-6 h-6 text-violet-500" />
            <span>Interactive Academic Schedule</span>
          </h2>
          <p className="text-xs text-slate-500">
            Click on any session to review topic details, mark completion, or initiate adaptive rescheduling.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* View Toggle */}
          <div className="flex p-1 bg-slate-100 dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-xl text-xs font-semibold">
            {['day', 'week', 'month'].map((v) => (
              <button
                key={v}
                onClick={() => setView(v)}
                className={`px-3 py-1.5 rounded-lg capitalize transition-all ${
                  view === v
                    ? 'bg-white dark:bg-navy-800 text-slate-900 dark:text-white shadow-sm'
                    : 'text-slate-500 hover:text-slate-900 dark:hover:text-white'
                }`}
              >
                {v}
              </button>
            ))}
          </div>

          {/* Date Navigator */}
          <div className="flex items-center gap-1 bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-xl px-2 py-1">
            <button onClick={handlePrev} className="p-1 rounded-lg text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800">
              <ChevronLeft className="w-4 h-4" />
            </button>
            <span className="text-xs font-bold text-slate-800 dark:text-slate-200 px-2 min-w-[120px] text-center">
              {weekDays[0].toLocaleDateString([], { month: 'short', day: 'numeric' })} – {weekDays[6].toLocaleDateString([], { month: 'short', day: 'numeric', year: 'numeric' })}
            </span>
            <button onClick={handleNext} className="p-1 rounded-lg text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800">
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Main Calendar Grid */}
      <div className="flex-1 bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl overflow-hidden flex flex-col shadow-sm">
        {/* Days Header */}
        <div className="grid grid-cols-8 border-b border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-navy-950/50 text-xs font-bold text-slate-500">
          <div className="py-3 px-3 text-center border-r border-slate-200 dark:border-slate-800">
            Time
          </div>
          {weekDays.map((d, idx) => {
            const isToday = new Date().toDateString() === d.toDateString();
            return (
              <div
                key={idx}
                className={`py-3 px-2 text-center border-r border-slate-200 dark:border-slate-800 last:border-r-0 ${
                  isToday ? 'bg-violet-500/10 text-violet-600 dark:text-violet-400 font-extrabold' : ''
                }`}
              >
                <span>{DAYS[idx]}</span>
                <span className="block text-sm font-extrabold text-slate-800 dark:text-white mt-0.5">
                  {d.getDate()}
                </span>
              </div>
            );
          })}
        </div>

        {/* Scrollable Slots Grid */}
        <div className="flex-1 overflow-y-auto">
          {HOURS.map((hour) => (
            <div key={hour} className="grid grid-cols-8 border-b border-slate-100 dark:border-slate-800/60 min-h-[58px]">
              {/* Hour Label */}
              <div className="p-2 text-[11px] font-semibold text-slate-400 text-center border-r border-slate-200 dark:border-slate-800 select-none">
                {String(hour).padStart(2, '0')}:00
              </div>

              {/* Day Columns */}
              {weekDays.map((d, dayIdx) => {
                const dayDateStr = d.toISOString().split('T')[0];

                // Find sessions starting in this hour on this day
                const matchingSessions = sessions.filter((s) => {
                  const sStart = new Date(s.start_at);
                  return (
                    sStart.toISOString().split('T')[0] === dayDateStr &&
                    sStart.getHours() === hour
                  );
                });

                return (
                  <div
                    key={dayIdx}
                    className="p-1 border-r border-slate-100 dark:border-slate-800/60 last:border-r-0 relative space-y-1 hover:bg-slate-50/40 dark:hover:bg-navy-850/30 transition-colors"
                  >
                    {matchingSessions.map((s) => {
                      const isCompleted = s.status === 'completed';
                      const isMissed = s.status === 'missed';

                      return (
                        <div
                          key={s.id}
                          onClick={() => setSelectedSession(s)}
                          style={{ borderLeftColor: s.subject_color || '#6366f1' }}
                          className={`p-2 rounded-xl text-xs border-l-4 shadow-sm cursor-pointer transition-all hover:scale-[1.02] ${
                            isCompleted
                              ? 'bg-emerald-50 dark:bg-emerald-950/30 border-emerald-500 text-emerald-800 dark:text-emerald-300'
                              : isMissed
                              ? 'bg-amber-50 dark:bg-amber-950/30 border-amber-500 text-amber-800 dark:text-amber-300'
                              : 'bg-white dark:bg-navy-800 text-slate-900 dark:text-white border border-slate-200 dark:border-slate-700/60'
                          }`}
                        >
                          <div className="flex items-center justify-between font-bold truncate">
                            <span className="truncate">{s.subject_name}</span>
                            <span className="text-[10px] text-slate-400 ml-1">
                              {s.duration_minutes}m
                            </span>
                          </div>
                          <p className="text-[10px] text-slate-500 truncate mt-0.5">
                            {s.topic_name || s.assignment_title || s.session_type}
                          </p>
                        </div>
                      );
                    })}
                  </div>
                );
              })}
            </div>
          ))}
        </div>
      </div>

      {/* Session Details Action Drawer / Modal */}
      {selectedSession && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <div className="bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl max-w-md w-full p-6 shadow-2xl space-y-5">
            <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-slate-800">
              <span
                className="text-xs font-bold uppercase px-2.5 py-1 rounded-md"
                style={{
                  backgroundColor: `${selectedSession.subject_color}20`,
                  color: selectedSession.subject_color,
                }}
              >
                {selectedSession.session_type}
              </span>
              <button
                onClick={() => setSelectedSession(null)}
                className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 text-sm font-bold"
              >
                ✕
              </button>
            </div>

            <div>
              <h3 className="text-lg font-extrabold text-slate-900 dark:text-white">
                {selectedSession.subject_name}
              </h3>
              <p className="text-sm text-slate-500 mt-0.5">
                {selectedSession.topic_name || selectedSession.assignment_title || 'General Subject Study'}
              </p>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-navy-800 text-xs space-y-1.5 text-slate-600 dark:text-slate-300">
              <div className="flex items-center justify-between">
                <span>Start Time:</span>
                <strong className="text-slate-900 dark:text-white">
                  {new Date(selectedSession.start_at).toLocaleString([], { weekday: 'short', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}
                </strong>
              </div>
              <div className="flex items-center justify-between">
                <span>Duration:</span>
                <strong className="text-slate-900 dark:text-white">{selectedSession.duration_minutes} Minutes</strong>
              </div>
              <div className="flex items-center justify-between">
                <span>Current Status:</span>
                <strong className="capitalize text-violet-500">{selectedSession.status}</strong>
              </div>
            </div>

            {/* Actions */}
            <div className="space-y-2 pt-2">
              <button
                onClick={() => handleStatusChange(selectedSession.id, 'completed')}
                className="w-full py-2.5 rounded-xl font-bold bg-emerald-600 hover:bg-emerald-500 text-white text-xs shadow-md transition-all flex items-center justify-center gap-2"
              >
                <CheckCircle2 className="w-4 h-4" />
                <span>Mark Session as Completed</span>
              </button>

              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => handleStatusChange(selectedSession.id, 'missed')}
                  className="py-2.5 rounded-xl font-semibold bg-amber-500/10 hover:bg-amber-500/20 text-amber-600 dark:text-amber-400 border border-amber-500/20 text-xs transition-all flex items-center justify-center gap-1.5"
                >
                  <XCircle className="w-3.5 h-3.5" />
                  <span>Mark Missed</span>
                </button>

                <button
                  onClick={() => handleTriggerReschedule(selectedSession)}
                  className="py-2.5 rounded-xl font-semibold bg-violet-600/10 hover:bg-violet-600/20 text-violet-600 dark:text-violet-400 border border-violet-600/20 text-xs transition-all flex items-center justify-center gap-1.5"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Reschedule</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

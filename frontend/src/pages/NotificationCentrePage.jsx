import React, { useState, useEffect } from 'react';
import {
  Bell,
  CheckCircle2,
  Clock,
  AlertTriangle,
  GraduationCap,
  RotateCcw,
  RefreshCw,
  Check,
} from 'lucide-react';
import { notificationsApi } from '../api/client';

export default function NotificationCentrePage() {
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [checking, setChecking] = useState(false);

  useEffect(() => {
    fetchNotifications();
  }, []);

  const fetchNotifications = async () => {
    setLoading(true);
    try {
      const res = await notificationsApi.list();
      setNotifications(res.data.notifications || []);
      setUnreadCount(res.data.unread_count || 0);
    } catch (err) {
      console.error('Error fetching notifications:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleMarkRead = async (id) => {
    try {
      await notificationsApi.markRead(id);
      fetchNotifications();
    } catch (err) {
      console.error('Error marking as read:', err);
    }
  };

  const handleMarkAllRead = async () => {
    try {
      await notificationsApi.markAllRead();
      fetchNotifications();
    } catch (err) {
      console.error('Error marking all as read:', err);
    }
  };

  const handleCheckReminders = async () => {
    setChecking(true);
    try {
      await notificationsApi.check();
      fetchNotifications();
    } catch (err) {
      console.error('Error running reminder scan:', err);
    } finally {
      setChecking(false);
    }
  };

  const getKindIcon = (kind) => {
    switch (kind) {
      case 'session_start':
        return <Clock className="w-5 h-5 text-violet-500" />;
      case 'assignment_deadline':
        return <AlertTriangle className="w-5 h-5 text-pink-500" />;
      case 'exam_alert':
        return <GraduationCap className="w-5 h-5 text-indigo-500" />;
      case 'missed_session':
        return <AlertTriangle className="w-5 h-5 text-amber-500" />;
      case 'revision_due':
        return <RotateCcw className="w-5 h-5 text-emerald-500" />;
      default:
        return <Bell className="w-5 h-5 text-slate-400" />;
    }
  };

  return (
    <div className="p-8 space-y-6 max-w-4xl mx-auto">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Bell className="w-6 h-6 text-violet-500" />
            <span>Notification Centre & Smart Reminders</span>
          </h2>
          <p className="text-xs text-slate-500">
            Deduplicated reminders for upcoming sessions, exam countdowns, missed recovery, and spaced revisions.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleCheckReminders}
            disabled={checking}
            className="px-3 py-1.5 rounded-xl font-semibold bg-slate-100 dark:bg-navy-850 hover:bg-slate-200 dark:hover:bg-navy-800 text-slate-700 dark:text-slate-300 text-xs transition-all flex items-center gap-1.5"
            title="Scan database for any trigger conditions right now"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${checking ? 'animate-spin' : ''}`} />
            <span>Scan Reminders</span>
          </button>

          {unreadCount > 0 && (
            <button
              onClick={handleMarkAllRead}
              className="px-3.5 py-1.5 rounded-xl font-bold bg-violet-600 hover:bg-violet-500 text-white text-xs shadow-md transition-all flex items-center gap-1.5"
            >
              <Check className="w-3.5 h-3.5" />
              <span>Mark All Read</span>
            </button>
          )}
        </div>
      </div>

      {/* Notifications List */}
      <div className="space-y-3">
        {notifications.map((n) => (
          <div
            key={n.id}
            className={`p-4 rounded-2xl border transition-all flex items-start justify-between gap-4 shadow-sm ${
              !n.is_read
                ? 'bg-violet-50/40 dark:bg-violet-950/20 border-violet-200 dark:border-violet-900/50'
                : 'bg-white dark:bg-navy-900 border-slate-200 dark:border-slate-800 opacity-80'
            }`}
          >
            <div className="flex items-start gap-3.5">
              <div className="p-2 rounded-xl bg-slate-100 dark:bg-navy-800 shrink-0 mt-0.5">
                {getKindIcon(n.kind)}
              </div>
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <h4 className="font-bold text-sm text-slate-900 dark:text-white">
                    {n.title}
                  </h4>
                  {!n.is_read && (
                    <span className="w-2 h-2 rounded-full bg-violet-500" />
                  )}
                </div>
                <p className="text-xs text-slate-600 dark:text-slate-300">
                  {n.message}
                </p>
                <span className="text-[10px] text-slate-400 block">
                  {new Date(n.created_at).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
            </div>

            {!n.is_read && (
              <button
                onClick={() => handleMarkRead(n.id)}
                className="text-xs font-semibold text-violet-600 dark:text-violet-400 hover:underline shrink-0"
              >
                Mark read
              </button>
            )}
          </div>
        ))}

        {notifications.length === 0 && (
          <div className="py-16 text-center text-sm text-slate-400 bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl">
            You're all caught up! No notifications or reminders right now.
          </div>
        )}
      </div>
    </div>
  );
}

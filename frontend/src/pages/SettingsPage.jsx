import React, { useState, useEffect } from 'react';
import {
  Settings,
  Moon,
  Sun,
  Bell,
  CheckCircle,
  Save,
  LogOut,
  User,
} from 'lucide-react';
import { profileApi } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

export default function SettingsPage() {
  const { user, profile, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const [prefs, setPrefs] = useState({
    theme: 'system',
    notifications_enabled: true,
    browser_notifications: false,
    reminder_lead_minutes: 15,
    weekly_summary: true,
  });

  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState('');

  useEffect(() => {
    profileApi.getPreferences()
      .then((res) => setPrefs(res.data))
      .catch((err) => console.error('Error fetching preferences:', err));
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSuccess('');
    try {
      await profileApi.updatePreferences({
        ...prefs,
        reminder_lead_minutes: Number(prefs.reminder_lead_minutes),
      });
      setSuccess('Application preferences saved.');
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to update preferences.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="p-8 space-y-8 max-w-4xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Settings className="w-6 h-6 text-violet-500" />
          <span>Application Settings</span>
        </h2>
        <p className="text-xs text-slate-500">
          Manage reminder lead times, notification channels, visual theme, and account authentication.
        </p>
      </div>

      {success && (
        <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/40 text-emerald-700 dark:text-emerald-300 text-sm flex items-center gap-2">
          <CheckCircle className="w-5 h-5 text-emerald-500" />
          <span>{success}</span>
        </div>
      )}

      {/* Preferences Form */}
      <form onSubmit={handleSave} className="space-y-6">
        {/* Notification Settings */}
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
            <Bell className="w-4 h-4 text-violet-500" />
            <span>Smart Reminders & Notifications</span>
          </h3>

          <div className="space-y-3">
            <label className="flex items-center justify-between p-3.5 rounded-xl bg-slate-50 dark:bg-navy-850 cursor-pointer">
              <div>
                <span className="font-bold text-sm text-slate-900 dark:text-white block">
                  Enable In-App Notifications
                </span>
                <span className="text-xs text-slate-500">
                  Receive alerts for upcoming sessions, exam countdowns, and missed recoveries.
                </span>
              </div>
              <input
                type="checkbox"
                checked={prefs.notifications_enabled}
                onChange={(e) => setPrefs({ ...prefs, notifications_enabled: e.target.checked })}
                className="w-5 h-5 text-violet-600 rounded"
              />
            </label>

            <label className="flex items-center justify-between p-3.5 rounded-xl bg-slate-50 dark:bg-navy-850 cursor-pointer">
              <div>
                <span className="font-bold text-sm text-slate-900 dark:text-white block">
                  Browser Desktop Notifications
                </span>
                <span className="text-xs text-slate-500">
                  Request native browser permission for session starting alerts.
                </span>
              </div>
              <input
                type="checkbox"
                checked={prefs.browser_notifications}
                onChange={(e) => setPrefs({ ...prefs, browser_notifications: e.target.checked })}
                className="w-5 h-5 text-violet-600 rounded"
              />
            </label>
          </div>

          <div className="pt-2">
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
              Reminder Lead Time Before Session Starts (Minutes)
            </label>
            <select
              value={prefs.reminder_lead_minutes}
              onChange={(e) => setPrefs({ ...prefs, reminder_lead_minutes: e.target.value })}
              className="w-full sm:w-64 px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
            >
              <option value="5">5 Minutes Before</option>
              <option value="10">10 Minutes Before</option>
              <option value="15">15 Minutes Before (Standard)</option>
              <option value="30">30 Minutes Before</option>
              <option value="60">1 Hour Before</option>
            </select>
          </div>
        </div>

        {/* Visual Appearance */}
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
            {theme === 'dark' ? <Moon className="w-4 h-4 text-violet-400" /> : <Sun className="w-4 h-4 text-amber-500" />}
            <span>Theme & Display Mode</span>
          </h3>

          <div className="flex items-center gap-4">
            <button
              type="button"
              onClick={toggleTheme}
              className="px-4 py-2 rounded-xl text-sm font-semibold border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-navy-800 flex items-center gap-2 text-slate-800 dark:text-slate-200"
            >
              {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4" />}
              <span>Currently in {theme === 'dark' ? 'Dark' : 'Light'} Mode (Click to Toggle)</span>
            </button>
          </div>
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="px-6 py-2.5 rounded-xl font-bold bg-violet-600 hover:bg-violet-500 text-white shadow-md shadow-violet-500/20 transition-all flex items-center gap-2 text-sm"
          >
            <Save className="w-4 h-4" />
            <span>{saving ? 'Saving...' : 'Save Settings'}</span>
          </button>
        </div>
      </form>

      {/* Account Info and Logout */}
      <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
          <User className="w-4 h-4 text-slate-400" />
          <span>Account Credentials</span>
        </h3>

        <div className="text-xs text-slate-500 space-y-1">
          <p>Logged in as: <strong className="text-slate-800 dark:text-slate-200">{user?.email}</strong></p>
          <p>Student Name: <strong className="text-slate-800 dark:text-slate-200">{profile?.name}</strong></p>
        </div>

        <div className="pt-2">
          <button
            onClick={logout}
            className="px-4 py-2 rounded-xl text-xs font-bold bg-red-500/10 hover:bg-red-500/20 text-red-600 dark:text-red-400 border border-red-500/20 transition-all flex items-center gap-1.5"
          >
            <LogOut className="w-3.5 h-3.5" />
            <span>Sign Out of StudySync AI</span>
          </button>
        </div>
      </div>
    </div>
  );
}

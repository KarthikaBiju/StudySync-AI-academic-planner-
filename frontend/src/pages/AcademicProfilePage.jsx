import React, { useEffect, useState } from 'react';
import {
  User,
  Clock,
  Calendar,
  Save,
  Plus,
  Trash2,
  CheckCircle,
  AlertCircle,
} from 'lucide-react';
import { profileApi, availabilityApi } from '../api/client';
import { useAuth } from '../context/AuthContext';

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

export default function AcademicProfilePage() {
  const { profile, refreshProfile } = useAuth();
  const [formData, setFormData] = useState({
    name: '',
    institution: '',
    course: '',
    semester: 1,
    academic_goals: '',
    daily_study_hours: 4.0,
    preferred_start_time: '09:00',
    preferred_end_time: '21:00',
    session_minutes: 60,
    min_session_minutes: 30,
    max_session_minutes: 120,
    break_minutes: 10,
  });

  const [availability, setAvailability] = useState([]);
  const [newBlock, setNewBlock] = useState({
    day_of_week: 0,
    start_time: '09:00',
    end_time: '13:00',
    kind: 'college',
    label: 'College Lectures',
  });

  const [saving, setSaving] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    if (profile) {
      setFormData({
        name: profile.name || '',
        institution: profile.institution || '',
        course: profile.course || '',
        semester: profile.semester || 1,
        academic_goals: profile.academic_goals || '',
        daily_study_hours: profile.daily_study_hours || 4.0,
        preferred_start_time: profile.preferred_start_time || '09:00',
        preferred_end_time: profile.preferred_end_time || '21:00',
        session_minutes: profile.session_minutes || 60,
        min_session_minutes: profile.min_session_minutes || 30,
        max_session_minutes: profile.max_session_minutes || 120,
        break_minutes: profile.break_minutes || 10,
      });
    }
    fetchAvailability();
  }, [profile]);

  const fetchAvailability = async () => {
    try {
      const res = await availabilityApi.list();
      setAvailability(res.data);
    } catch (err) {
      console.error('Error fetching availability:', err);
    }
  };

  const handleProfileSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setStatusMsg('');
    setErrorMsg('');
    try {
      await profileApi.updateProfile({
        ...formData,
        semester: Number(formData.semester),
        daily_study_hours: Number(formData.daily_study_hours),
        session_minutes: Number(formData.session_minutes),
        min_session_minutes: Number(formData.min_session_minutes),
        max_session_minutes: Number(formData.max_session_minutes),
        break_minutes: Number(formData.break_minutes),
      });
      await refreshProfile();
      setStatusMsg('Academic profile preferences updated successfully.');
    } catch (err) {
      setErrorMsg(err.response?.data?.error || 'Failed to update profile settings.');
    } finally {
      setSaving(false);
    }
  };

  const handleAddBlock = async (e) => {
    e.preventDefault();
    try {
      await availabilityApi.create({
        ...newBlock,
        day_of_week: Number(newBlock.day_of_week),
      });
      fetchAvailability();
      setNewBlock({
        day_of_week: 0,
        start_time: '09:00',
        end_time: '13:00',
        kind: 'college',
        label: '',
      });
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to add unavailable block.');
    }
  };

  const handleDeleteBlock = async (id) => {
    try {
      await availabilityApi.delete(id);
      fetchAvailability();
    } catch (err) {
      console.error('Error deleting block:', err);
    }
  };

  return (
    <div className="p-8 space-y-8 max-w-5xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white">
          Academic Profile & Scheduling Constraints
        </h2>
        <p className="text-sm text-slate-500">
          Configure semester information, daily hours, and recurring college availability.
        </p>
      </div>

      {statusMsg && (
        <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/40 text-emerald-700 dark:text-emerald-300 text-sm flex items-center gap-2">
          <CheckCircle className="w-5 h-5 text-emerald-500" />
          <span>{statusMsg}</span>
        </div>
      )}

      {errorMsg && (
        <div className="p-4 rounded-xl bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900/40 text-red-700 dark:text-red-300 text-sm flex items-center gap-2">
          <AlertCircle className="w-5 h-5 text-red-500" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Main Form */}
      <form onSubmit={handleProfileSubmit} className="space-y-6">
        {/* Basic Student Information */}
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
            <User className="w-4 h-4 text-violet-500" />
            <span>Student & Semester Information</span>
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Full Name
              </label>
              <input
                type="text"
                required
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Institution / University
              </label>
              <input
                type="text"
                value={formData.institution}
                onChange={(e) => setFormData({ ...formData, institution: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Course / Major
              </label>
              <input
                type="text"
                value={formData.course}
                onChange={(e) => setFormData({ ...formData, course: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Current Semester
              </label>
              <input
                type="number"
                min="1"
                max="12"
                value={formData.semester}
                onChange={(e) => setFormData({ ...formData, semester: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
              Academic Goals & Target Grades
            </label>
            <textarea
              rows="3"
              value={formData.academic_goals}
              onChange={(e) => setFormData({ ...formData, academic_goals: e.target.value })}
              placeholder="e.g. Maintain 3.8+ GPA, master data structures, prepare for graduate admissions."
              className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
            />
          </div>
        </div>

        {/* Study Time Constraints for CP-SAT Optimizer */}
        <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
          <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
            <Clock className="w-4 h-4 text-cyan-500" />
            <span>Optimization Parameters & Time Preferences</span>
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Daily Study Cap (Hours)
              </label>
              <input
                type="number"
                step="0.5"
                min="1"
                max="16"
                value={formData.daily_study_hours}
                onChange={(e) => setFormData({ ...formData, daily_study_hours: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Preferred Study Start
              </label>
              <input
                type="time"
                value={formData.preferred_start_time}
                onChange={(e) => setFormData({ ...formData, preferred_start_time: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Preferred Study End
              </label>
              <input
                type="time"
                value={formData.preferred_end_time}
                onChange={(e) => setFormData({ ...formData, preferred_end_time: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 pt-2">
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Session Length (Mins)
              </label>
              <input
                type="number"
                step="15"
                min="30"
                max="180"
                value={formData.session_minutes}
                onChange={(e) => setFormData({ ...formData, session_minutes: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Min Session (Mins)
              </label>
              <input
                type="number"
                step="15"
                min="15"
                max="60"
                value={formData.min_session_minutes}
                onChange={(e) => setFormData({ ...formData, min_session_minutes: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Max Session (Mins)
              </label>
              <input
                type="number"
                step="15"
                min="60"
                max="240"
                value={formData.max_session_minutes}
                onChange={(e) => setFormData({ ...formData, max_session_minutes: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
                Rest Break (Mins)
              </label>
              <input
                type="number"
                step="5"
                min="0"
                max="60"
                value={formData.break_minutes}
                onChange={(e) => setFormData({ ...formData, break_minutes: e.target.value })}
                className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 focus:outline-none focus:ring-2 focus:ring-violet-500"
              />
            </div>
          </div>

          <div className="pt-2 flex justify-end">
            <button
              type="submit"
              disabled={saving}
              className="px-6 py-2.5 rounded-xl font-bold bg-violet-600 hover:bg-violet-500 text-white shadow-md shadow-violet-500/20 transition-all flex items-center gap-2 text-sm"
            >
              <Save className="w-4 h-4" />
              <span>{saving ? 'Saving...' : 'Save Profile Settings'}</span>
            </button>
          </div>
        </div>
      </form>

      {/* Availability / College Timetable Blocks */}
      <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-6">
        <div>
          <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
            <Calendar className="w-4 h-4 text-amber-500" />
            <span>Recurring Unavailable Blocks (College Lectures & Commutes)</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            The CP-SAT optimizer treats these as hard constraints and will never schedule study sessions inside them.
          </p>
        </div>

        {/* Existing Blocks List */}
        <div className="space-y-2">
          {availability.map((block) => (
            <div
              key={block.id}
              className="p-3.5 rounded-xl bg-slate-50 dark:bg-navy-800/60 border border-slate-200 dark:border-slate-700/60 flex items-center justify-between text-sm"
            >
              <div className="flex items-center gap-3">
                <span className="font-bold text-slate-900 dark:text-white w-24">
                  {DAYS[block.day_of_week]}
                </span>
                <span className="text-xs font-semibold px-2 py-0.5 rounded-md bg-amber-500/10 text-amber-600 dark:text-amber-400">
                  {block.start_time} - {block.end_time}
                </span>
                <span className="text-xs text-slate-500">
                  {block.label || block.kind}
                </span>
              </div>
              <button
                onClick={() => handleDeleteBlock(block.id)}
                className="text-slate-400 hover:text-red-500 p-1 rounded-lg"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
          {availability.length === 0 && (
            <p className="text-xs text-slate-400 italic">No recurring unavailable blocks configured.</p>
          )}
        </div>

        {/* Add Block Form */}
        <form onSubmit={handleAddBlock} className="pt-4 border-t border-slate-200 dark:border-slate-800 grid grid-cols-1 sm:grid-cols-5 gap-3 items-end">
          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Day</label>
            <select
              value={newBlock.day_of_week}
              onChange={(e) => setNewBlock({ ...newBlock, day_of_week: e.target.value })}
              className="w-full px-3 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
            >
              {DAYS.map((d, idx) => (
                <option key={idx} value={idx}>{d}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Start Time</label>
            <input
              type="time"
              required
              value={newBlock.start_time}
              onChange={(e) => setNewBlock({ ...newBlock, start_time: e.target.value })}
              className="w-full px-3 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">End Time</label>
            <input
              type="time"
              required
              value={newBlock.end_time}
              onChange={(e) => setNewBlock({ ...newBlock, end_time: e.target.value })}
              className="w-full px-3 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Label</label>
            <input
              type="text"
              placeholder="e.g. Physics Lab"
              value={newBlock.label}
              onChange={(e) => setNewBlock({ ...newBlock, label: e.target.value })}
              className="w-full px-3 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
            />
          </div>
          <div>
            <button
              type="submit"
              className="w-full py-2 rounded-xl text-sm font-bold bg-slate-800 hover:bg-slate-700 dark:bg-slate-700 dark:hover:bg-slate-600 text-white flex items-center justify-center gap-1.5"
            >
              <Plus className="w-4 h-4" />
              <span>Add Block</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

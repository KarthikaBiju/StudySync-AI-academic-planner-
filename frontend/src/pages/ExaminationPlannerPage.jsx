import React, { useState, useEffect } from 'react';
import {
  GraduationCap,
  Plus,
  Calendar,
  Clock,
  Trash2,
  AlertCircle,
  Sparkles,
} from 'lucide-react';
import { examsApi, subjectsApi } from '../api/client';

export default function ExaminationPlannerPage() {
  const [exams, setExams] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);

  const [formData, setFormData] = useState({
    title: '',
    subject_id: '',
    exam_type: 'semester',
    exam_date: '',
    duration_minutes: 180,
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [exRes, subRes] = await Promise.all([
        examsApi.list(),
        subjectsApi.list(),
      ]);
      setExams(exRes.data);
      setSubjects(subRes.data);
      if (subRes.data.length > 0 && !formData.subject_id) {
        setFormData((prev) => ({ ...prev, subject_id: subRes.data[0].id }));
      }
    } catch (err) {
      console.error('Error fetching exams:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await examsApi.create({
        ...formData,
        subject_id: Number(formData.subject_id),
        duration_minutes: Number(formData.duration_minutes),
      });
      setShowModal(false);
      setFormData({
        title: '',
        subject_id: subjects[0]?.id || '',
        exam_type: 'semester',
        exam_date: '',
        duration_minutes: 180,
      });
      fetchData();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to register examination.');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete examination?')) return;
    try {
      await examsApi.delete(id);
      fetchData();
    } catch (err) {
      console.error('Error deleting exam:', err);
    }
  };

  return (
    <div className="p-8 space-y-6 max-w-6xl mx-auto">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <GraduationCap className="w-6 h-6 text-indigo-500" />
            <span>Examination Planner & Countdown</span>
          </h2>
          <p className="text-xs text-slate-500">
            Track midterm, semester, and practical examinations. The optimizer automatically boosts urgency as dates approach.
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="px-4 py-2.5 rounded-xl font-bold bg-indigo-600 hover:bg-indigo-500 text-white text-xs shadow-md shadow-indigo-500/20 transition-all flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          <span>Add Examination</span>
        </button>
      </div>

      {/* Grid of Exams */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {exams.map((exam) => {
          const examDt = new Date(exam.exam_date);
          const daysLeft = Math.ceil((examDt - new Date()) / (1000 * 60 * 60 * 24));
          const isUrgent = daysLeft >= 0 && daysLeft <= 5;
          const isPast = daysLeft < 0;

          return (
            <div
              key={exam.id}
              className={`p-6 rounded-3xl bg-white dark:bg-navy-900 border flex flex-col justify-between shadow-sm space-y-4 ${
                isUrgent
                  ? 'border-indigo-400 dark:border-indigo-800'
                  : 'border-slate-200 dark:border-slate-800'
              }`}
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span
                    className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-md"
                    style={{
                      backgroundColor: `${exam.subject_color || '#6366f1'}20`,
                      color: exam.subject_color || '#6366f1',
                    }}
                  >
                    {exam.subject_name}
                  </span>
                  <span
                    className={`text-xs font-extrabold px-2.5 py-1 rounded-full ${
                      isPast
                        ? 'bg-slate-100 dark:bg-navy-800 text-slate-400'
                        : isUrgent
                        ? 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/30'
                        : 'bg-indigo-500/10 text-indigo-600 dark:text-indigo-400'
                    }`}
                  >
                    {isPast ? 'Concluded' : daysLeft === 0 ? 'Today!' : `in ${daysLeft} days`}
                  </span>
                </div>

                <h3 className="font-bold text-lg text-slate-900 dark:text-white">
                  {exam.title}
                </h3>

                <p className="text-xs uppercase font-semibold text-slate-400">
                  {exam.exam_type} Examination
                </p>
              </div>

              <div className="pt-3 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-xs text-slate-500">
                <div className="space-y-0.5">
                  <div className="flex items-center gap-1 font-semibold text-slate-700 dark:text-slate-300">
                    <Calendar className="w-3.5 h-3.5 text-slate-400" />
                    <span>{examDt.toLocaleDateString([], { month: 'short', day: 'numeric', year: 'numeric' })}</span>
                  </div>
                  <span className="text-[11px] text-slate-400">
                    {examDt.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} • {exam.duration_minutes}m duration
                  </span>
                </div>

                <button
                  onClick={() => handleDelete(exam.id)}
                  className="p-1.5 text-slate-400 hover:text-red-500 rounded-lg"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          );
        })}

        {exams.length === 0 && (
          <div className="col-span-full py-16 text-center text-sm text-slate-400 bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl">
            No upcoming examinations registered. Add exams to trigger automated study preparation schedules.
          </div>
        )}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <div className="bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-slate-800">
              <h3 className="font-bold text-lg text-slate-900 dark:text-white">
                Register Examination
              </h3>
              <button onClick={() => setShowModal(false)} className="text-slate-400">✕</button>
            </div>

            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Exam Title</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. End Semester Theory Examination"
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Subject</label>
                  <select
                    value={formData.subject_id}
                    onChange={(e) => setFormData({ ...formData, subject_id: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  >
                    {subjects.map((s) => (
                      <option key={s.id} value={s.id}>{s.name}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Type</label>
                  <select
                    value={formData.exam_type}
                    onChange={(e) => setFormData({ ...formData, exam_type: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  >
                    <option value="semester">Semester Final</option>
                    <option value="internal">Internal / Midterm</option>
                    <option value="practical">Practical / Lab Exam</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Date & Time</label>
                  <input
                    type="datetime-local"
                    required
                    value={formData.exam_date}
                    onChange={(e) => setFormData({ ...formData, exam_date: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Duration (Mins)</label>
                  <input
                    type="number"
                    step="15"
                    min="30"
                    max="360"
                    value={formData.duration_minutes}
                    onChange={(e) => setFormData({ ...formData, duration_minutes: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  />
                </div>
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-500"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 rounded-xl text-xs font-bold bg-indigo-600 hover:bg-indigo-500 text-white shadow-md"
                >
                  Save Examination
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

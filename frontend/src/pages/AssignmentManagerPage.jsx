import React, { useState, useEffect } from 'react';
import {
  CheckSquare,
  Plus,
  Clock,
  AlertCircle,
  CheckCircle2,
  Trash2,
  Calendar,
  Sparkles,
} from 'lucide-react';
import { assignmentsApi, subjectsApi, rescheduleApi } from '../api/client';

export default function AssignmentManagerPage({ onOpenReschedule }) {
  const [assignments, setAssignments] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);

  // Form
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    title: '',
    subject_id: '',
    description: '',
    kind: 'assignment',
    deadline: '',
    estimated_hours: 2.0,
    priority: 3,
  });

  useEffect(() => {
    fetchData();
  }, [statusFilter]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [assignRes, subRes] = await Promise.all([
        assignmentsApi.list(statusFilter || undefined),
        subjectsApi.list(),
      ]);
      setAssignments(assignRes.data);
      setSubjects(subRes.data);
      if (subRes.data.length > 0 && !formData.subject_id) {
        setFormData((prev) => ({ ...prev, subject_id: subRes.data[0].id }));
      }
    } catch (err) {
      console.error('Error fetching assignments:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      const created = await assignmentsApi.create({
        ...formData,
        subject_id: formData.subject_id ? Number(formData.subject_id) : undefined,
        estimated_hours: Number(formData.estimated_hours),
        priority: Number(formData.priority),
      });
      setShowModal(false);
      setFormData({
        title: '',
        subject_id: subjects[0]?.id || '',
        description: '',
        kind: 'assignment',
        deadline: '',
        estimated_hours: 2.0,
        priority: 3,
      });
      fetchData();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to create assignment.');
    }
  };

  const handleStatusToggle = async (assign) => {
    const nextStatus = assign.status === 'completed' ? 'pending' : 'completed';
    try {
      await assignmentsApi.update(assign.id, { status: nextStatus });
      fetchData();
    } catch (err) {
      console.error('Error updating assignment status:', err);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this assignment?')) return;
    try {
      await assignmentsApi.delete(id);
      fetchData();
    } catch (err) {
      console.error('Error deleting assignment:', err);
    }
  };

  const handleFitIntoTimetable = async (assignmentId) => {
    try {
      await rescheduleApi.proposeTask(assignmentId);
      if (onOpenReschedule) onOpenReschedule();
    } catch (err) {
      alert(err.response?.data?.error || 'Could not compute schedule proposal.');
    }
  };

  return (
    <div className="p-8 space-y-6 max-w-6xl mx-auto">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <CheckSquare className="w-6 h-6 text-pink-500" />
            <span>Academic Tasks & Assignment Manager</span>
          </h2>
          <p className="text-xs text-slate-500">
            Track coursework, milestone deadlines, and fit urgent submissions into your schedule.
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="px-4 py-2.5 rounded-xl font-bold bg-pink-600 hover:bg-pink-500 text-white text-xs shadow-md shadow-pink-500/20 transition-all flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          <span>New Academic Task</span>
        </button>
      </div>

      {/* Filter Tabs */}
      <div className="flex gap-2 text-xs font-semibold">
        {[
          { label: 'All Tasks', val: '' },
          { label: 'Pending', val: 'pending' },
          { label: 'In Progress', val: 'in_progress' },
          { label: 'Completed', val: 'completed' },
        ].map((tab) => (
          <button
            key={tab.val}
            onClick={() => setStatusFilter(tab.val)}
            className={`px-3.5 py-1.5 rounded-xl border transition-all ${
              statusFilter === tab.val
                ? 'bg-slate-900 dark:bg-white text-white dark:text-slate-900 border-transparent shadow-sm'
                : 'bg-white dark:bg-navy-900 text-slate-600 dark:text-slate-400 border-slate-200 dark:border-slate-800'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Assignment Cards List */}
      <div className="space-y-3">
        {assignments.map((item) => {
          const isOverdue =
            item.status !== 'completed' && new Date(item.deadline) < new Date();
          const isDone = item.status === 'completed';

          return (
            <div
              key={item.id}
              className={`p-5 rounded-2xl bg-white dark:bg-navy-900 border transition-all flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-sm ${
                isOverdue
                  ? 'border-red-400 dark:border-red-800/80'
                  : 'border-slate-200 dark:border-slate-800'
              }`}
            >
              <div className="flex items-start gap-4">
                <button
                  onClick={() => handleStatusToggle(item)}
                  className={`mt-1 w-5 h-5 rounded-md border flex items-center justify-center transition-colors ${
                    isDone
                      ? 'bg-emerald-500 border-emerald-500 text-white'
                      : 'border-slate-300 dark:border-slate-600 hover:border-violet-500'
                  }`}
                >
                  {isDone && <CheckCircle2 className="w-4 h-4" />}
                </button>
                <div className="space-y-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span
                      className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-md"
                      style={{
                        backgroundColor: `${item.subject_color || '#6366f1'}20`,
                        color: item.subject_color || '#6366f1',
                      }}
                    >
                      {item.subject_name || 'General Task'}
                    </span>
                    <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-md bg-slate-100 dark:bg-navy-800 text-slate-500">
                      {item.kind}
                    </span>
                    {isOverdue && (
                      <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-md bg-red-500/10 text-red-500 border border-red-500/20">
                        Overdue
                      </span>
                    )}
                  </div>
                  <h3
                    className={`font-bold text-base text-slate-900 dark:text-white ${
                      isDone ? 'line-through text-slate-400 dark:text-slate-500' : ''
                    }`}
                  >
                    {item.title}
                  </h3>
                  {item.description && (
                    <p className="text-xs text-slate-500">{item.description}</p>
                  )}
                </div>
              </div>

              <div className="flex items-center gap-4 text-xs shrink-0 self-end sm:self-center">
                <div className="text-right space-y-0.5">
                  <div className="flex items-center gap-1 font-semibold text-slate-700 dark:text-slate-300">
                    <Clock className="w-3.5 h-3.5 text-slate-400" />
                    <span>{new Date(item.deadline).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}</span>
                  </div>
                  <span className="text-[11px] text-slate-400 block">
                    {item.estimated_hours}h estimated work
                  </span>
                </div>

                {!isDone && (
                  <button
                    onClick={() => handleFitIntoTimetable(item.id)}
                    className="px-3 py-1.5 rounded-xl font-semibold bg-violet-500/10 text-violet-600 dark:text-violet-400 border border-violet-500/20 hover:bg-violet-500/20 transition-all flex items-center gap-1"
                    title="Run CP-SAT optimizer to place study slots before deadline"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Fit In Schedule</span>
                  </button>
                )}

                <button
                  onClick={() => handleDelete(item.id)}
                  className="p-1.5 text-slate-400 hover:text-red-500 rounded-lg"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          );
        })}

        {assignments.length === 0 && (
          <div className="py-12 text-center text-sm text-slate-400 bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl">
            No academic assignments found for this filter.
          </div>
        )}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <div className="bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-slate-800">
              <h3 className="font-bold text-lg text-slate-900 dark:text-white">
                Add Academic Task / Assignment
              </h3>
              <button onClick={() => setShowModal(false)} className="text-slate-400">✕</button>
            </div>

            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Title</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Distributed Consensus Report"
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
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Task Kind</label>
                  <select
                    value={formData.kind}
                    onChange={(e) => setFormData({ ...formData, kind: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  >
                    <option value="assignment">Assignment</option>
                    <option value="project">Project Milestone</option>
                    <option value="presentation">Presentation</option>
                    <option value="other">Other Task</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Deadline Date & Time</label>
                <input
                  type="datetime-local"
                  required
                  value={formData.deadline}
                  onChange={(e) => setFormData({ ...formData, deadline: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Estimated Hours</label>
                  <input
                    type="number"
                    step="0.5"
                    min="0.5"
                    max="50"
                    value={formData.estimated_hours}
                    onChange={(e) => setFormData({ ...formData, estimated_hours: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Priority (1 to 5)</label>
                  <input
                    type="number"
                    min="1"
                    max="5"
                    value={formData.priority}
                    onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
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
                  className="px-5 py-2 rounded-xl text-xs font-bold bg-pink-600 hover:bg-pink-500 text-white shadow-md"
                >
                  Save Task
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

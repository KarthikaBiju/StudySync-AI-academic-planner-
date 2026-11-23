import React, { useState, useEffect } from 'react';
import {
  BookOpen,
  Plus,
  Trash2,
  Edit2,
  CheckCircle,
  Clock,
  Sparkles,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import { subjectsApi } from '../api/client';

export default function SubjectsPage() {
  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expandedSubId, setExpandedSubId] = useState(null);

  // Subject Modal
  const [showSubjectModal, setShowSubjectModal] = useState(false);
  const [subjectForm, setSubjectForm] = useState({
    name: '',
    difficulty: 3,
    priority: 3,
    color: '#6366f1',
    target_weekly_hours: 4.0,
  });

  // Topic Modal
  const [showTopicModal, setShowTopicModal] = useState(false);
  const [targetSubjectId, setTargetSubjectId] = useState(null);
  const [topicForm, setTopicForm] = useState({
    name: '',
    estimated_hours: 2.0,
    status: 'not_started',
  });

  useEffect(() => {
    fetchSubjects();
  }, []);

  const fetchSubjects = async () => {
    setLoading(true);
    try {
      const res = await subjectsApi.list();
      setSubjects(res.data);
      if (res.data.length > 0 && !expandedSubId) {
        setExpandedSubId(res.data[0].id);
      }
    } catch (err) {
      console.error('Error fetching subjects:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateSubject = async (e) => {
    e.preventDefault();
    try {
      await subjectsApi.create({
        ...subjectForm,
        difficulty: Number(subjectForm.difficulty),
        priority: Number(subjectForm.priority),
        target_weekly_hours: Number(subjectForm.target_weekly_hours),
      });
      setShowSubjectModal(false);
      setSubjectForm({
        name: '',
        difficulty: 3,
        priority: 3,
        color: '#6366f1',
        target_weekly_hours: 4.0,
      });
      fetchSubjects();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to create subject.');
    }
  };

  const handleDeleteSubject = async (id) => {
    if (!window.confirm('Delete this subject and its chapters?')) return;
    try {
      await subjectsApi.delete(id);
      fetchSubjects();
    } catch (err) {
      alert(err.response?.data?.error || 'Could not delete subject.');
    }
  };

  const handleCreateTopic = async (e) => {
    e.preventDefault();
    try {
      await subjectsApi.createTopic(targetSubjectId, {
        ...topicForm,
        estimated_hours: Number(topicForm.estimated_hours),
      });
      setShowTopicModal(false);
      setTopicForm({
        name: '',
        estimated_hours: 2.0,
        status: 'not_started',
      });
      fetchSubjects();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to create topic.');
    }
  };

  const handleDeleteTopic = async (topicId) => {
    try {
      await subjectsApi.deleteTopic(topicId);
      fetchSubjects();
    } catch (err) {
      console.error('Error deleting topic:', err);
    }
  };

  const handleTopicStatus = async (topicId, currentStatus) => {
    const next = currentStatus === 'completed' ? 'in_progress' : 'completed';
    try {
      await subjectsApi.updateTopic(topicId, { status: next });
      fetchSubjects();
    } catch (err) {
      console.error('Error updating topic:', err);
    }
  };

  return (
    <div className="p-8 space-y-6 max-w-6xl mx-auto">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-violet-500" />
            <span>Academic Subjects & Chapters</span>
          </h2>
          <p className="text-xs text-slate-500">
            Define course difficulty, target study hours, and syllabus topics for the CP-SAT engine.
          </p>
        </div>

        <button
          onClick={() => setShowSubjectModal(true)}
          className="px-4 py-2.5 rounded-xl font-bold bg-violet-600 hover:bg-violet-500 text-white text-xs shadow-md shadow-violet-500/20 transition-all flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          <span>New Subject</span>
        </button>
      </div>

      {/* Subjects Accordion / List */}
      <div className="space-y-4">
        {subjects.map((s) => {
          const isExpanded = expandedSubId === s.id;
          const topics = s.topics || [];
          const completedTopics = topics.filter((t) => t.status === 'completed').length;

          return (
            <div
              key={s.id}
              className="bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl overflow-hidden shadow-sm"
            >
              {/* Subject Header */}
              <div
                className="p-5 flex items-center justify-between cursor-pointer hover:bg-slate-50/60 dark:hover:bg-navy-850/40 transition-colors"
                onClick={() => setExpandedSubId(isExpanded ? null : s.id)}
              >
                <div className="flex items-center gap-4">
                  <div
                    className="w-4 h-12 rounded-full shrink-0"
                    style={{ backgroundColor: s.color || '#6366f1' }}
                  />
                  <div>
                    <h3 className="font-bold text-lg text-slate-900 dark:text-white">
                      {s.name}
                    </h3>
                    <div className="flex items-center gap-3 text-xs text-slate-400 mt-0.5">
                      <span>Difficulty: <strong className="text-amber-500">{s.difficulty}/5</strong></span>
                      <span>•</span>
                      <span>Priority: <strong className="text-violet-500">{s.priority}/5</strong></span>
                      <span>•</span>
                      <span>Target: {s.target_weekly_hours || 4}h/week</span>
                      <span>•</span>
                      <span>{completedTopics}/{topics.length} topics finished</span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      setTargetSubjectId(s.id);
                      setShowTopicModal(true);
                    }}
                    className="px-3 py-1.5 rounded-xl text-xs font-semibold bg-violet-50 dark:bg-violet-950/40 text-violet-600 dark:text-violet-400 border border-violet-200 dark:border-violet-900/40 hover:bg-violet-100 flex items-center gap-1"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    <span>Add Chapter</span>
                  </button>

                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDeleteSubject(s.id);
                    }}
                    className="p-1.5 text-slate-400 hover:text-red-500 rounded-lg"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>

                  <div className="text-slate-400 p-1">
                    {isExpanded ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
                  </div>
                </div>
              </div>

              {/* Topics / Chapters Drawer */}
              {isExpanded && (
                <div className="px-6 pb-6 pt-2 border-t border-slate-100 dark:border-slate-800/80 bg-slate-50/30 dark:bg-navy-950/20 space-y-2">
                  <h4 className="text-xs uppercase font-bold text-slate-400 tracking-wider mb-3">
                    Course Topics & Estimated Completion Hours
                  </h4>

                  {topics.map((t) => (
                    <div
                      key={t.id}
                      className="p-3.5 rounded-2xl bg-white dark:bg-navy-800 border border-slate-200 dark:border-slate-700/60 flex items-center justify-between text-xs"
                    >
                      <div className="flex items-center gap-3">
                        <button
                          onClick={() => handleTopicStatus(t.id, t.status)}
                          className={`w-5 h-5 rounded-md border flex items-center justify-center transition-colors ${
                            t.status === 'completed'
                              ? 'bg-emerald-500 border-emerald-500 text-white'
                              : 'border-slate-300 dark:border-slate-600'
                          }`}
                        >
                          {t.status === 'completed' && <CheckCircle className="w-3.5 h-3.5" />}
                        </button>
                        <span className={`font-semibold text-sm ${t.status === 'completed' ? 'line-through text-slate-400' : 'text-slate-800 dark:text-slate-200'}`}>
                          {t.name}
                        </span>
                      </div>

                      <div className="flex items-center gap-4 text-slate-500">
                        <span>{t.estimated_hours}h</span>
                        <span className="capitalize px-2 py-0.5 rounded-md bg-slate-100 dark:bg-navy-900 text-[10px] font-bold">
                          {t.status.replace('_', ' ')}
                        </span>
                        <button
                          onClick={() => handleDeleteTopic(t.id)}
                          className="p-1 hover:text-red-500 text-slate-400"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  ))}

                  {topics.length === 0 && (
                    <p className="text-xs text-slate-400 italic py-2">
                      No chapters defined for this subject yet. Click "+ Add Chapter" to add topics.
                    </p>
                  )}
                </div>
              )}
            </div>
          );
        })}

        {subjects.length === 0 && (
          <div className="py-16 text-center text-sm text-slate-400 bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl">
            No subjects created yet. Add your university courses to begin timetable scheduling.
          </div>
        )}
      </div>

      {/* New Subject Modal */}
      {showSubjectModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <div className="bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-slate-800">
              <h3 className="font-bold text-lg text-slate-900 dark:text-white">
                Add Academic Subject
              </h3>
              <button onClick={() => setShowSubjectModal(false)} className="text-slate-400">✕</button>
            </div>

            <form onSubmit={handleCreateSubject} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Subject Name</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Distributed Systems"
                  value={subjectForm.name}
                  onChange={(e) => setSubjectForm({ ...subjectForm, name: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Difficulty (1-5)</label>
                  <input
                    type="number"
                    min="1"
                    max="5"
                    value={subjectForm.difficulty}
                    onChange={(e) => setSubjectForm({ ...subjectForm, difficulty: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Priority (1-5)</label>
                  <input
                    type="number"
                    min="1"
                    max="5"
                    value={subjectForm.priority}
                    onChange={(e) => setSubjectForm({ ...subjectForm, priority: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Weekly Target (Hrs)</label>
                  <input
                    type="number"
                    step="0.5"
                    min="1"
                    max="30"
                    value={subjectForm.target_weekly_hours}
                    onChange={(e) => setSubjectForm({ ...subjectForm, target_weekly_hours: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Color Tag</label>
                  <input
                    type="color"
                    value={subjectForm.color}
                    onChange={(e) => setSubjectForm({ ...subjectForm, color: e.target.value })}
                    className="w-full h-9 rounded-xl border border-slate-200 dark:border-slate-700 cursor-pointer bg-slate-50 dark:bg-navy-800 p-1"
                  />
                </div>
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowSubjectModal(false)}
                  className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-500"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 rounded-xl text-xs font-bold bg-violet-600 hover:bg-violet-500 text-white shadow-md"
                >
                  Save Subject
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* New Topic Modal */}
      {showTopicModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <div className="bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-slate-800">
              <h3 className="font-bold text-lg text-slate-900 dark:text-white">
                Add Chapter / Topic
              </h3>
              <button onClick={() => setShowTopicModal(false)} className="text-slate-400">✕</button>
            </div>

            <form onSubmit={handleCreateTopic} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Topic Name</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Raft Consensus Algorithm"
                  value={topicForm.name}
                  onChange={(e) => setTopicForm({ ...topicForm, name: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">Estimated Hours to Master</label>
                <input
                  type="number"
                  step="0.5"
                  min="0.5"
                  max="40"
                  value={topicForm.estimated_hours}
                  onChange={(e) => setTopicForm({ ...topicForm, estimated_hours: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
                />
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowTopicModal(false)}
                  className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-500"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 rounded-xl text-xs font-bold bg-violet-600 hover:bg-violet-500 text-white shadow-md"
                >
                  Add Topic
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

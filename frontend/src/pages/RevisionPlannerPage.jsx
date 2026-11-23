import React, { useState, useEffect } from 'react';
import {
  RotateCcw,
  CheckCircle,
  Clock,
  Sparkles,
  BookOpen,
  Brain,
  Award,
  AlertCircle,
} from 'lucide-react';
import { revisionsApi, subjectsApi } from '../api/client';

const UNDERSTANDING_OPTIONS = [
  { rating: 1, label: 'Very Difficult', desc: 'Struggled to recall; needs immediate review tomorrow.', color: 'bg-red-500/10 text-red-600 dark:text-red-400 border-red-500/30' },
  { rating: 2, label: 'Difficult', desc: 'Recalled partially with significant effort.', color: 'bg-orange-500/10 text-orange-600 dark:text-orange-400 border-orange-500/30' },
  { rating: 3, label: 'Moderate', desc: 'Standard recall with minor hesitations.', color: 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30' },
  { rating: 4, label: 'Good', desc: 'Clear comprehension; intervals will expand.', color: 'bg-cyan-500/10 text-cyan-600 dark:text-cyan-400 border-cyan-500/30' },
  { rating: 5, label: 'Excellent', desc: 'Flawless recall; longest interval projection.', color: 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30' },
];

export default function RevisionPlannerPage() {
  const [dueRevisions, setDueRevisions] = useState([]);
  const [allRevisions, setAllRevisions] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [selectedTopic, setSelectedTopic] = useState(null);
  const [selectedRating, setSelectedRating] = useState(4);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [dueRes, allRes, subRes] = await Promise.all([
        revisionsApi.getDue(),
        revisionsApi.list(),
        subjectsApi.list(),
      ]);
      setDueRevisions(dueRes.data);
      setAllRevisions(allRes.data);
      setSubjects(subRes.data);
    } catch (err) {
      console.error('Error fetching revisions:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleLogRevision = async (topicId) => {
    setSubmitting(true);
    setFeedback(null);
    try {
      const res = await revisionsApi.log({
        topic_id: topicId,
        understanding: Number(selectedRating),
      });
      setFeedback(res.data.feedback);
      setSelectedTopic(null);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to record spaced repetition feedback.');
    } finally {
      setSubmitting(false);
    }
  };

  // Flatten all topics from subjects for the dropdown
  const allTopics = subjects.flatMap((s) => (s.topics || []).map((t) => ({ ...t, subject_name: s.name })));

  return (
    <div className="p-8 space-y-8 max-w-6xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <RotateCcw className="w-6 h-6 text-emerald-500" />
          <span>SM-2 Spaced Repetition Revision Planner</span>
        </h2>
        <p className="text-xs text-slate-500">
          Scientifically scheduled recall intervals based on SuperMemo SM-2. Automatically adjusts intervals according to retention.
        </p>
      </div>

      {feedback && (
        <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/40 text-emerald-800 dark:text-emerald-300 text-sm flex items-center gap-2">
          <CheckCircle className="w-5 h-5 text-emerald-500 shrink-0" />
          <span>{feedback}</span>
        </div>
      )}

      {/* Due Today Queue */}
      <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Clock className="w-5 h-5 text-amber-500" />
            <h3 className="font-bold text-base text-slate-900 dark:text-white">
              Topics Due for Revision ({dueRevisions.length})
            </h3>
          </div>
          <span className="text-xs font-semibold text-slate-400">
            Interval Elapsed • Ready for Assessment
          </span>
        </div>

        {dueRevisions.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {dueRevisions.map((rev) => (
              <div
                key={rev.id}
                className="p-5 rounded-2xl bg-slate-50 dark:bg-navy-800/60 border border-slate-200 dark:border-slate-700/60 flex flex-col justify-between space-y-3"
              >
                <div>
                  <span className="text-[10px] uppercase font-bold text-violet-500 block mb-1">
                    {rev.subject_name || 'Subject'}
                  </span>
                  <h4 className="font-bold text-base text-slate-900 dark:text-white">
                    {rev.topic_name}
                  </h4>
                  <p className="text-xs text-slate-400 mt-1">
                    Repetitions: <strong>{rev.repetitions}</strong> • Ease Factor: <strong>{rev.ease_factor}</strong>
                  </p>
                </div>

                <button
                  onClick={() => setSelectedTopic({ id: rev.topic_id, name: rev.topic_name })}
                  className="w-full py-2 rounded-xl text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-md transition-all flex items-center justify-center gap-1.5"
                >
                  <Brain className="w-4 h-4" />
                  <span>Log Recall Assessment</span>
                </button>
              </div>
            ))}
          </div>
        ) : (
          <div className="py-8 text-center text-sm text-slate-400">
            All revision schedules are currently up to date! You can also review and rate any topic below.
          </div>
        )}
      </div>

      {/* Manual Topic Rating Section */}
      <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
          <Brain className="w-5 h-5 text-violet-500" />
          <span>Active Recall Assessment (Any Chapter Topic)</span>
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 items-end">
          <div>
            <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1">
              Select Chapter / Topic
            </label>
            <select
              value={selectedTopic?.id || ''}
              onChange={(e) => {
                const found = allTopics.find((t) => t.id === Number(e.target.value));
                setSelectedTopic(found || null);
              }}
              className="w-full px-3.5 py-2.5 rounded-xl text-sm bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-slate-700"
            >
              <option value="">-- Choose a Topic to Review --</option>
              {allTopics.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name} ({t.subject_name})
                </option>
              ))}
            </select>
          </div>

          <div>
            {selectedTopic && (
              <button
                onClick={() => handleLogRevision(selectedTopic.id)}
                disabled={submitting}
                className="w-full py-2.5 rounded-xl text-sm font-bold bg-violet-600 hover:bg-violet-500 text-white shadow-md transition-all flex items-center justify-center gap-2"
              >
                <Sparkles className="w-4 h-4" />
                <span>Submit Recall Rating</span>
              </button>
            )}
          </div>
        </div>

        {/* Rating Selector */}
        {selectedTopic && (
          <div className="pt-4 border-t border-slate-100 dark:border-slate-800/80 space-y-3">
            <span className="text-xs font-bold uppercase text-slate-400 tracking-wider">
              Select Your Recall Understanding Level
            </span>
            <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
              {UNDERSTANDING_OPTIONS.map((opt) => (
                <button
                  key={opt.rating}
                  type="button"
                  onClick={() => setSelectedRating(opt.rating)}
                  className={`p-3 rounded-2xl border text-left transition-all ${
                    selectedRating === opt.rating
                      ? `${opt.color} ring-2 ring-violet-500 font-bold scale-[1.02]`
                      : 'border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-navy-850 text-slate-600 dark:text-slate-300'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-extrabold text-sm">{opt.rating}</span>
                    <span className="text-[11px] font-semibold">{opt.label}</span>
                  </div>
                  <p className="text-[10px] text-slate-400 leading-tight">{opt.desc}</p>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Revision History Log */}
      <div className="p-6 rounded-3xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <h3 className="font-bold text-base text-slate-900 dark:text-white">
          Spaced Repetition Progression Log
        </h3>

        <div className="space-y-2">
          {allRevisions.map((rev) => (
            <div
              key={rev.id}
              className="p-3.5 rounded-xl bg-slate-50 dark:bg-navy-800/60 border border-slate-200 dark:border-slate-700/60 flex items-center justify-between text-xs"
            >
              <div>
                <span className="font-bold text-slate-900 dark:text-white">
                  {rev.topic_name}
                </span>
                <span className="text-slate-400 ml-2">({rev.subject_name})</span>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  Reviewed on {new Date(rev.studied_at).toLocaleDateString([], { month: 'short', day: 'numeric' })} • Repetition #{rev.repetitions}
                </p>
              </div>

              <div className="text-right">
                <span className="font-semibold text-emerald-600 dark:text-emerald-400 block">
                  Next due: {new Date(rev.next_revision_at).toLocaleDateString([], { month: 'short', day: 'numeric' })}
                </span>
                <span className="text-[11px] text-slate-400">
                  Interval: {rev.interval_days}d • EF: {rev.ease_factor}
                </span>
              </div>
            </div>
          ))}

          {allRevisions.length === 0 && (
            <p className="text-xs text-slate-400 italic">No revisions logged yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}

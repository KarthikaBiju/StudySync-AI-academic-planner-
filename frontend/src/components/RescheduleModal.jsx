import React, { useState, useEffect } from 'react';
import { AlertCircle, CheckCircle, Clock, X, ArrowRight, ShieldCheck, RefreshCw } from 'lucide-react';
import { rescheduleApi } from '../api/client';

export default function RescheduleModal({ isOpen, onClose, onSuccess, initialSessionId }) {
  const [loading, setLoading] = useState(false);
  const [proposal, setProposal] = useState(null);
  const [error, setError] = useState('');
  const [applying, setApplying] = useState(false);

  useEffect(() => {
    if (isOpen) {
      fetchProposal();
    } else {
      setProposal(null);
      setError('');
    }
  }, [isOpen, initialSessionId]);

  const fetchProposal = async () => {
    setLoading(true);
    setError('');
    try {
      let res;
      if (initialSessionId) {
        res = await rescheduleApi.proposeMissed(initialSessionId);
      } else {
        // Find first missed session
        const detectRes = await rescheduleApi.detectMissed();
        const missed = detectRes.data.missed_sessions;
        if (missed && missed.length > 0) {
          res = await rescheduleApi.proposeMissed(missed[0].id);
        } else {
          setError('No missed sessions detected in your timetable.');
          setLoading(false);
          return;
        }
      }
      setProposal(res.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to compute adaptive rescheduling proposal.');
    } finally {
      setLoading(false);
    }
  };

  const handleConfirm = async () => {
    if (!proposal) return;
    setApplying(true);
    try {
      await rescheduleApi.confirm(proposal);
      if (onSuccess) onSuccess();
      onClose();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to apply schedule adjustment.');
    } finally {
      setApplying(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-2xl max-w-2xl w-full max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between bg-slate-50/50 dark:bg-navy-950/50">
          <div className="flex items-center gap-2">
            <RefreshCw className="w-5 h-5 text-violet-500 animate-spin-slow" />
            <h3 className="font-bold text-lg text-slate-900 dark:text-white">
              Adaptive Reschedule Proposal
            </h3>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 p-1 rounded-lg"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto space-y-6 flex-1">
          {loading ? (
            <div className="py-16 text-center space-y-3">
              <RefreshCw className="w-8 h-8 text-violet-500 animate-spin mx-auto" />
              <p className="text-sm font-medium text-slate-500">
                Running CP-SAT stability optimization to find replacement slots...
              </p>
            </div>
          ) : error ? (
            <div className="p-4 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900/40 text-amber-800 dark:text-amber-300 text-sm flex gap-3">
              <AlertCircle className="w-5 h-5 shrink-0 text-amber-500" />
              <div>
                <p className="font-semibold">Notice</p>
                <p>{error}</p>
              </div>
            </div>
          ) : proposal ? (
            <>
              {/* Algorithm Explanation Banner */}
              <div className="p-4 rounded-xl bg-violet-50/80 dark:bg-violet-950/40 border border-violet-200 dark:border-violet-900/50 text-sm">
                <div className="flex items-center gap-2 text-violet-700 dark:text-violet-300 font-semibold mb-1">
                  <ShieldCheck className="w-4 h-4" />
                  <span>Minimal Schedule Churn Optimization</span>
                </div>
                <p className="text-slate-600 dark:text-slate-300">
                  {proposal.explanation}
                </p>
                <div className="mt-3 flex gap-4 text-xs font-medium text-slate-500 dark:text-slate-400">
                  <span>Unaffected Sessions: <strong className="text-emerald-500">{proposal.unaffected_sessions_count}</strong></span>
                  <span>Moved Sessions: <strong className="text-amber-500">{proposal.moved_sessions.length}</strong></span>
                  <span>Churn Rate: <strong>{(proposal.churn_score * 100).toFixed(0)}%</strong></span>
                </div>
              </div>

              {/* 1. New Replacement Slots */}
              <div>
                <h4 className="text-xs uppercase font-bold text-slate-400 tracking-wider mb-2">
                  New / Recovered Sessions ({proposal.new_sessions.length})
                </h4>
                <div className="space-y-2">
                  {proposal.new_sessions.map((s, idx) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-between"
                    >
                      <div className="flex items-center gap-3">
                        <CheckCircle className="w-5 h-5 text-emerald-500 shrink-0" />
                        <div>
                          <p className="font-bold text-sm text-slate-900 dark:text-white">
                            {s.subject_name}
                          </p>
                          <p className="text-xs text-slate-500">
                            {s.topic_name || 'General Subject Study'} • {s.duration_minutes} mins
                          </p>
                        </div>
                      </div>
                      <div className="text-right">
                        <span className="text-xs font-semibold px-2.5 py-1 rounded-md bg-emerald-500/20 text-emerald-600 dark:text-emerald-400">
                          {new Date(s.start_at).toLocaleDateString([], { weekday: 'short', month: 'short', day: 'numeric' })} at {new Date(s.start_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 2. Displaced / Shifted Sessions */}
              {proposal.moved_sessions.length > 0 && (
                <div>
                  <h4 className="text-xs uppercase font-bold text-slate-400 tracking-wider mb-2">
                    Shifted Existing Sessions ({proposal.moved_sessions.length})
                  </h4>
                  <div className="space-y-2">
                    {proposal.moved_sessions.map((m, idx) => (
                      <div
                        key={idx}
                        className="p-3.5 rounded-xl bg-slate-100 dark:bg-navy-800/80 border border-slate-200 dark:border-slate-700/60 flex items-center justify-between text-xs"
                      >
                        <div>
                          <span className="font-bold text-slate-900 dark:text-white">{m.subject_name}</span>
                          <p className="text-slate-400">{m.change_reason}</p>
                        </div>
                        <div className="flex items-center gap-2 text-slate-500">
                          <span className="line-through">{new Date(m.old_start_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                          <ArrowRight className="w-3.5 h-3.5 text-violet-500" />
                          <span className="font-bold text-violet-600 dark:text-violet-400">
                            {new Date(m.new_start_at).toLocaleDateString([], { weekday: 'short' })} {new Date(m.new_start_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : null}
        </div>

        {/* Footer Actions */}
        <div className="px-6 py-4 border-t border-slate-200 dark:border-slate-800 flex items-center justify-end gap-3 bg-slate-50/50 dark:bg-navy-950/50">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl text-sm font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          >
            Decline
          </button>
          {proposal && (
            <button
              onClick={handleConfirm}
              disabled={applying}
              className="px-5 py-2 rounded-xl text-sm font-bold bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-500 hover:to-indigo-500 text-white shadow-lg shadow-violet-500/25 transition-all flex items-center gap-2"
            >
              {applying ? <RefreshCw className="w-4 h-4 animate-spin" /> : <CheckCircle className="w-4 h-4" />}
              <span>Confirm & Apply Changes</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

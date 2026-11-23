import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Bot,
  Send,
  Sparkles,
  ArrowRight,
  HelpCircle,
  RefreshCw,
  User,
} from 'lucide-react';
import { assistantApi } from '../api/client';

const QUICK_PROMPTS = [
  'What should I study today?',
  'Which subject should I prioritize?',
  'I missed sessions. Can you reorganize my timetable?',
  'How should I prepare for my upcoming examinations?',
  'Which topics have I not revised?',
  'How can I balance my workload?',
];

export default function AIAssistantPage({ onOpenReschedule }) {
  const navigate = useNavigate();
  const [messages, setMessages] = useState([
    {
      sender: 'assistant',
      text: "Hello! I'm your StudySync AI Academic Assistant. I can analyze your timetable, upcoming exams, missed sessions, and spaced repetition intervals to give you personalized guidance. How can I help you today?",
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async (messageText) => {
    const textToSend = messageText || input;
    if (!textToSend.trim() || loading) return;

    const userMsg = { sender: 'user', text: textToSend };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await assistantApi.chat(textToSend);
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          text: res.data.reply,
          action: res.data.action,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          text: 'Apologies, I encountered an issue accessing your academic progress. Please try again.',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleActionClick = (action) => {
    if (!action) return;
    if (action.type === 'navigate') {
      navigate(action.route);
    } else if (action.type === 'action' && action.action_id === 'trigger_reschedule') {
      if (onOpenReschedule) onOpenReschedule();
    }
  };

  return (
    <div className="p-8 max-w-4xl mx-auto flex flex-col h-[calc(100vh-4rem)] space-y-4">
      <div className="shrink-0">
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Bot className="w-6 h-6 text-violet-500" />
          <span>AI Academic Assistant</span>
        </h2>
        <p className="text-xs text-slate-500">
          Context-aware guidance based on your actual timetable, exam deadlines, and memory retention curves.
        </p>
      </div>

      {/* Quick Prompts Bar */}
      <div className="shrink-0 flex gap-2 overflow-x-auto pb-1 text-xs">
        {QUICK_PROMPTS.map((prompt, i) => (
          <button
            key={i}
            onClick={() => handleSend(prompt)}
            className="px-3 py-1.5 rounded-full bg-slate-100 dark:bg-navy-900 border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:bg-violet-50 dark:hover:bg-violet-950/40 hover:text-violet-600 dark:hover:text-violet-400 whitespace-nowrap transition-colors"
          >
            {prompt}
          </button>
        ))}
      </div>

      {/* Chat Messages Log */}
      <div className="flex-1 bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-6 overflow-y-auto space-y-4 shadow-sm">
        {messages.map((m, idx) => {
          const isUser = m.sender === 'user';
          return (
            <div
              key={idx}
              className={`flex gap-3 max-w-2xl ${isUser ? 'ml-auto flex-row-reverse' : ''}`}
            >
              <div
                className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
                  isUser
                    ? 'bg-violet-600 text-white'
                    : 'bg-violet-500/10 text-violet-500'
                }`}
              >
                {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
              </div>

              <div
                className={`p-4 rounded-2xl text-sm leading-relaxed space-y-3 ${
                  isUser
                    ? 'bg-violet-600 text-white rounded-tr-none'
                    : 'bg-slate-50 dark:bg-navy-800 text-slate-800 dark:text-slate-200 rounded-tl-none border border-slate-200 dark:border-slate-700/60'
                }`}
              >
                <div className="whitespace-pre-wrap">{m.text}</div>

                {m.action && (
                  <button
                    onClick={() => handleActionClick(m.action)}
                    className="mt-2 px-4 py-2 rounded-xl text-xs font-bold bg-violet-600 text-white hover:bg-violet-500 shadow-md transition-all flex items-center gap-1.5"
                  >
                    <span>{m.action.label}</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            </div>
          );
        })}

        {loading && (
          <div className="flex gap-3 max-w-xl">
            <div className="w-8 h-8 rounded-full bg-violet-500/10 text-violet-500 flex items-center justify-center">
              <Bot className="w-4 h-4" />
            </div>
            <div className="p-4 rounded-2xl bg-slate-50 dark:bg-navy-800 text-slate-500 text-xs flex items-center gap-2">
              <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              <span>Analyzing academic timetable and spaced repetition state...</span>
            </div>
          </div>
        )}
      </div>

      {/* Input Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        className="shrink-0 flex gap-2"
      >
        <input
          type="text"
          placeholder="Ask a question about your academic schedule or study priorities..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          className="flex-1 px-4 py-3 rounded-2xl text-sm bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-800 focus:outline-none focus:ring-2 focus:ring-violet-500 shadow-sm"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="px-5 py-3 rounded-2xl font-bold bg-violet-600 hover:bg-violet-500 disabled:opacity-50 text-white shadow-md shadow-violet-500/20 transition-all flex items-center gap-1.5"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
}

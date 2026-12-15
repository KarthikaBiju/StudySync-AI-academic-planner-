import React, { useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';

import Sidebar from './components/Sidebar';
import Header from './components/Header';
import RescheduleModal from './components/RescheduleModal';

import LandingPage from './pages/LandingPage';
import AuthPage from './pages/AuthPage';
import DashboardPage from './pages/DashboardPage';
import CalendarViewPage from './pages/CalendarViewPage';
import TimetableGeneratorPage from './pages/TimetableGeneratorPage';
import SubjectsPage from './pages/SubjectsPage';
import AssignmentManagerPage from './pages/AssignmentManagerPage';
import ExaminationPlannerPage from './pages/ExaminationPlannerPage';
import RevisionPlannerPage from './pages/RevisionPlannerPage';
import NotificationCentrePage from './pages/NotificationCentrePage';
import StudyAnalyticsPage from './pages/StudyAnalyticsPage';
import AIAssistantPage from './pages/AIAssistantPage';
import AcademicProfilePage from './pages/AcademicProfilePage';
import SettingsPage from './pages/SettingsPage';

function ProtectedLayout() {
  const { isAuthenticated, loading } = useAuth();
  const location = useLocation();

  const [rescheduleOpen, setRescheduleOpen] = useState(false);
  const [selectedSessionId, setSelectedSessionId] = useState(null);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 dark:bg-navy-950 flex items-center justify-center">
        <span className="text-sm font-semibold text-slate-500">Initializing StudySync AI...</span>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/auth" state={{ from: location }} replace />;
  }

  const getPageTitle = (pathname) => {
    switch (pathname) {
      case '/dashboard': return 'Student Dashboard';
      case '/calendar': return 'Timetable Calendar';
      case '/timetable-generator': return 'CP-SAT Timetable Optimizer';
      case '/subjects': return 'Subjects & Course Chapters';
      case '/assignments': return 'Academic Task & Assignment Manager';
      case '/examinations': return 'Examination Planner';
      case '/revisions': return 'Spaced Repetition Revision Planner';
      case '/analytics': return 'Productivity & Study Analytics';
      case '/assistant': return 'AI Study Assistant';
      case '/notifications': return 'Notification & Reminder Centre';
      case '/profile': return 'Academic Profile & Availability';
      case '/settings': return 'Settings & Preferences';
      default: return 'StudySync AI Platform';
    }
  };

  const handleOpenReschedule = (sessionId = null) => {
    setSelectedSessionId(sessionId);
    setRescheduleOpen(true);
  };

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50 dark:bg-navy-950 text-slate-900 dark:text-slate-100">
      <Sidebar mobileOpen={mobileMenuOpen} onCloseMobile={() => setMobileMenuOpen(false)} />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header
          title={getPageTitle(location.pathname)}
          onOpenReschedule={() => handleOpenReschedule()}
          onOpenMobileMenu={() => setMobileMenuOpen(true)}
        />
        <main className="flex-1 overflow-y-auto">
          <Routes>
            <Route path="/dashboard" element={<DashboardPage onOpenReschedule={handleOpenReschedule} />} />
            <Route
              path="/calendar"
              element={
                <CalendarViewPage
                  onOpenReschedule={() => setRescheduleOpen(true)}
                  onSelectSessionForReschedule={(id) => setSelectedSessionId(id)}
                />
              }
            />
            <Route path="/timetable-generator" element={<TimetableGeneratorPage />} />
            <Route path="/subjects" element={<SubjectsPage />} />
            <Route path="/assignments" element={<AssignmentManagerPage onOpenReschedule={() => setRescheduleOpen(true)} />} />
            <Route path="/examinations" element={<ExaminationPlannerPage />} />
            <Route path="/revisions" element={<RevisionPlannerPage />} />
            <Route path="/analytics" element={<StudyAnalyticsPage />} />
            <Route path="/assistant" element={<AIAssistantPage onOpenReschedule={() => setRescheduleOpen(true)} />} />
            <Route path="/notifications" element={<NotificationCentrePage />} />
            <Route path="/profile" element={<AcademicProfilePage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </main>
      </div>

      <RescheduleModal
        isOpen={rescheduleOpen}
        onClose={() => setRescheduleOpen(false)}
        initialSessionId={selectedSessionId}
        onSuccess={() => window.location.reload()}
      />
    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/auth" element={<AuthPage />} />
            <Route path="/*" element={<ProtectedLayout />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}

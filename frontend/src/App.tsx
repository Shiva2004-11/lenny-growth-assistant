import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { useEffect } from 'react';
import Login from './pages/Login';
import Register from './pages/Register';
import Chat from './pages/Chat';
import Settings from './pages/Settings';
import { useAuthStore } from './store/useAuthStore';
import ErrorBoundary from './components/ErrorBoundary';

// Protected Route wrapper
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const token = useAuthStore((state) => state.token);
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};

import { useChatStore } from './store/useChatStore';

function App() {
  console.log("Rendering App");
  const token = useAuthStore((state) => state.token);
  const theme = useChatStore((state) => state.theme);

  useEffect(() => {
    const root = document.documentElement;
    root.classList.remove('light', 'dark');
    if (theme === 'system') {
      const systemTheme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
      root.classList.add(systemTheme);
    } else {
      root.classList.add(theme);
    }
  }, [theme]);

  useEffect(() => {
    // We can verify token validity here if needed
  }, [token]);

  return (
    <Router>
      <ErrorBoundary>
        <div className="min-h-screen bg-background text-foreground flex flex-col">
          <Routes>
            <Route path="/" element={<Navigate to={token ? "/chat" : "/login"} replace />} />
            <Route path="/login" element={token ? <Navigate to="/chat" replace /> : <Login />} />
            <Route path="/register" element={token ? <Navigate to="/chat" replace /> : <Register />} />
            
            <Route path="/chat" element={<ProtectedRoute><Chat /></ProtectedRoute>} />
            <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />
            
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </div>
      </ErrorBoundary>
      <Toaster position="top-right" toastOptions={{ className: 'dark:bg-slate-800 dark:text-white' }} />
    </Router>
  );
}

export default App;

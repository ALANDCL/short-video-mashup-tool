import React from 'react';
import { CssBaseline } from '@mui/material';
import { ThemeModeProvider } from '@/renderer/theme/ThemeContext';
import { ErrorBoundary } from '@/renderer/components/common/ErrorBoundary';
import AppShell from '@/renderer/components/layout/AppShell';

const App: React.FC = () => (
  <ThemeModeProvider>
    <CssBaseline />
    <ErrorBoundary>
      <AppShell />
    </ErrorBoundary>
  </ThemeModeProvider>
);

export default App;

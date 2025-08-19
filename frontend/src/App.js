import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from 'react-query';
import { Toaster } from 'react-hot-toast';
import './App.css';

// Components
import Navigation from './components/Navigation';
import Dashboard from './pages/Dashboard';
import WorkerManagement from './pages/WorkerManagement';
import WorkerForm from './pages/WorkerForm';
import WorkerView from './pages/WorkerView';
import EventGeneration from './pages/EventGeneration';
import BatchProcessing from './pages/BatchProcessing';
import QueryInterface from './pages/QueryInterface';
import StatusMonitoring from './pages/StatusMonitoring';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="min-h-screen bg-gray-50">
          <Navigation />
          <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/workers" element={<WorkerManagement />} />
              <Route path="/workers/new" element={<WorkerForm />} />
              <Route path="/workers/edit/:id" element={<WorkerForm />} />
              <Route path="/workers/view/:id" element={<WorkerView />} />
              <Route path="/events" element={<EventGeneration />} />
              <Route path="/batches" element={<BatchProcessing />} />
              <Route path="/query" element={<QueryInterface />} />
              <Route path="/status" element={<StatusMonitoring />} />
            </Routes>
          </main>
          <Toaster 
            position="top-right"
            toastOptions={{
              duration: 4000,
              style: {
                background: '#363636',
                color: '#fff',
              },
            }}
          />
        </div>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
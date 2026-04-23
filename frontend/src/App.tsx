import { Routes, Route, Navigate } from 'react-router-dom';
import AppLayout from './components/Layout';
import Dashboard from './pages/Dashboard';
import PiiSettings from './pages/PiiSettings';
import CustomRules from './pages/CustomRules';
import Endpoints from './pages/Endpoints';
import Monitoring from './pages/Monitoring';
import Playground from './pages/Playground';

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/pii-settings" element={<PiiSettings />} />
        <Route path="/custom-rules" element={<CustomRules />} />
        <Route path="/endpoints" element={<Endpoints />} />
        <Route path="/monitoring" element={<Monitoring />} />
        <Route path="/playground" element={<Playground />} />
      </Route>
    </Routes>
  );
}

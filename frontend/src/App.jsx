import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { Box } from '@mui/material';
import Sidebar from './layout/Sidebar';
import Topbar from './layout/Topbar';
import Dashboard from './pages/Dashboard';
import MeetingList from './pages/MeetingList';
import MeetingDetail from './pages/MeetingDetail';
import LiveMeeting from './pages/LiveMeeting';
import './App.css';

function App() {
  const [mobileOpen, setMobileOpen] = React.useState(false);

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  return (
    <Box sx={{ 
      display: 'flex', 
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #F5F7FA 0%, #E8F0FE 50%, #F0E8FE 100%)',
    }}>
      <Sidebar mobileOpen={mobileOpen} onDrawerToggle={handleDrawerToggle} />
      <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
        <Topbar onMenuClick={handleDrawerToggle} />
        <Box component="main" sx={{ 
          flexGrow: 1, 
          p: 3, 
          mt: 8,
          maxWidth: '1400px',
          mx: 'auto',
          width: '100%',
        }}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/live" element={<LiveMeeting />} />
            <Route path="/meetings" element={<MeetingList />} />
            <Route path="/meetings/:id" element={<MeetingDetail />} />
          </Routes>
        </Box>
      </Box>
    </Box>
  );
}

export default App;


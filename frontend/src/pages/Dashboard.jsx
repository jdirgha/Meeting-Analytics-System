import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
  Alert,
} from '@mui/material';
import {
  Mic as MicIcon,
  Timer as TimerIcon,
  Label as LabelIcon,
  CheckCircle as CheckCircleIcon,
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
} from 'recharts';
import { meetingApi } from '../api/client';
import { format } from 'date-fns';

function MetricCard({ title, value, icon, color }) {
  return (
    <Card elevation={2}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box>
            <Typography variant="h4" fontWeight="bold" color={color}>
              {value}
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
              {title}
            </Typography>
          </Box>
          <Box sx={{ color, fontSize: 48, opacity: 0.3 }}>
            {icon}
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
}

function Dashboard() {
  const navigate = useNavigate();
  const [meetings, setMeetings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchMeetings();
  }, []);

  const fetchMeetings = async () => {
    try {
      setLoading(true);
      const response = await meetingApi.getMeetings();
      setMeetings(response.meetings || []);
      setError(null);
    } catch (err) {
      console.error('Error fetching meetings:', err);
      setError('Failed to load meetings. Please ensure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 400 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  // Calculate metrics
  const totalMeetings = meetings.length;
  const totalDuration = meetings.reduce((sum, m) => sum + (m.duration || 0), 0);
  const totalTopics = meetings.reduce((sum, m) => sum + (m.topics?.length || 0), 0);
  const totalActions = meetings.reduce((sum, m) => sum + (m.action_items?.length || 0), 0);

  // Prepare chart data - meetings over time
  const meetingsOverTime = meetings
    .slice(0, 10)
    .reverse()
    .map((m) => ({
      date: format(new Date(m.created_at), 'MM/dd'),
      count: 1,
      name: m.title.substring(0, 20),
    }));

  // Topic distribution across all meetings
  const topicCounts = {};
  meetings.forEach((m) => {
    m.topics?.forEach((topic) => {
      const name = topic.name.substring(0, 30);
      topicCounts[name] = (topicCounts[name] || 0) + topic.count;
    });
  });

  const topTopics = Object.entries(topicCounts)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([name, count]) => ({ name, count }));

  return (
    <Box>
      <Typography variant="h4" fontWeight="bold" gutterBottom>
        Dashboard Overview
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Analytics and insights from your meetings
      </Typography>

      {/* Metrics */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Total Meetings"
            value={totalMeetings}
            icon={<MicIcon />}
            color="primary.main"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Total Duration"
            value={`${(totalDuration / 60).toFixed(0)}m`}
            icon={<TimerIcon />}
            color="secondary.main"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Topics Identified"
            value={totalTopics}
            icon={<LabelIcon />}
            color="success.main"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Action Items"
            value={totalActions}
            icon={<CheckCircleIcon />}
            color="warning.main"
          />
        </Grid>
      </Grid>

      {/* Charts */}
      <Grid container spacing={3}>
        {/* Recent Meetings Timeline */}
        <Grid item xs={12} md={6}>
          <Card elevation={2}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recent Meetings
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={meetingsOverTime}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Line
                    type="monotone"
                    dataKey="count"
                    stroke="#1976d2"
                    strokeWidth={2}
                    dot={{ r: 5 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Top Topics */}
        <Grid item xs={12} md={6}>
          <Card elevation={2}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Top Discussion Topics
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={topTopics}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="name"
                    angle={-45}
                    textAnchor="end"
                    height={100}
                    interval={0}
                  />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#1976d2" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Meetings List */}
        <Grid item xs={12}>
          <Card elevation={2}>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">
                  Recent Meetings
                </Typography>
                <Typography
                  variant="button"
                  color="primary"
                  sx={{ cursor: 'pointer' }}
                  onClick={() => navigate('/meetings')}
                >
                  View All
                </Typography>
              </Box>

              {meetings.length === 0 ? (
                <Typography variant="body2" color="text.secondary">
                  No meetings yet. Upload your first meeting to get started!
                </Typography>
              ) : (
                <Box>
                  {meetings.slice(0, 5).map((meeting) => (
                    <Box
                      key={meeting.id}
                      sx={{
                        p: 2,
                        mb: 1,
                        borderRadius: 1,
                        border: 1,
                        borderColor: 'divider',
                        cursor: 'pointer',
                        '&:hover': {
                          bgcolor: 'action.hover',
                        },
                      }}
                      onClick={() => navigate(`/meetings/${meeting.id}`)}
                    >
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Box>
                          <Typography variant="subtitle1" fontWeight="bold">
                            {meeting.title}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {format(new Date(meeting.created_at), 'PPp')} • {(meeting.duration / 60).toFixed(1)} min
                          </Typography>
                        </Box>
                        <Box sx={{ display: 'flex', gap: 1 }}>
                          {meeting.topics?.length > 0 && (
                            <Typography variant="caption" sx={{ bgcolor: 'primary.light', px: 1, py: 0.5, borderRadius: 1 }}>
                              {meeting.topics.length} topics
                            </Typography>
                          )}
                          {meeting.action_items?.length > 0 && (
                            <Typography variant="caption" sx={{ bgcolor: 'warning.light', px: 1, py: 0.5, borderRadius: 1 }}>
                              {meeting.action_items.length} actions
                            </Typography>
                          )}
                        </Box>
                      </Box>
                    </Box>
                  ))}
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Dashboard;


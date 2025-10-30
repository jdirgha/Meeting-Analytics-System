import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Button,
  Grid,
  CircularProgress,
  Alert,
  Breadcrumbs,
  Link,
  IconButton,
  Chip,
} from '@mui/material';
import {
  ArrowBack as BackIcon,
  Refresh as RefreshIcon,
  Delete as DeleteIcon,
} from '@mui/icons-material';
import { meetingApi } from '../api/client';
import { format } from 'date-fns';
import SummaryCard from '../components/SummaryCard';
import TopicBarChart from '../components/TopicBarChart';
import TranscriptViewer from '../components/TranscriptViewer';
import EngagementTimeline from '../components/EngagementTimeline';

function MeetingDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [meeting, setMeeting] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchMeetingDetails();
  }, [id]);

  const fetchMeetingDetails = async () => {
    try {
      setLoading(true);
      const response = await meetingApi.getMeeting(id);
      setMeeting(response.data);
      setError(null);
    } catch (err) {
      console.error('Error fetching meeting:', err);
      setError('Failed to load meeting details');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Are you sure you want to delete this meeting?')) {
      return;
    }

    try {
      await meetingApi.deleteMeeting(id);
      navigate('/meetings');
    } catch (err) {
      console.error('Delete error:', err);
      alert('Failed to delete meeting');
    }
  };

  const handleReanalyze = async () => {
    if (!window.confirm('Reanalyze this meeting? This will regenerate the summary, topics, and insights.')) {
      return;
    }

    try {
      await meetingApi.reanalyzeMeeting(id);
      alert('Meeting reanalysis started!');
      setTimeout(() => fetchMeetingDetails(), 2000);
    } catch (err) {
      console.error('Reanalyze error:', err);
      alert('Failed to reanalyze meeting');
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 400 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !meeting) {
    return (
      <Box>
        <Alert severity="error" sx={{ mb: 2 }}>
          {error || 'Meeting not found'}
        </Alert>
        <Button variant="outlined" startIcon={<BackIcon />} onClick={() => navigate('/meetings')}>
          Back to Meetings
        </Button>
      </Box>
    );
  }

  return (
    <Box>
      {/* Breadcrumbs */}
      <Breadcrumbs sx={{ mb: 2 }}>
        <Link
          underline="hover"
          color="inherit"
          sx={{ cursor: 'pointer' }}
          onClick={() => navigate('/meetings')}
        >
          Meetings
        </Link>
        <Typography color="text.primary">{meeting.title}</Typography>
      </Breadcrumbs>

      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 3 }}>
        <Box>
          <Typography variant="h4" fontWeight="bold" gutterBottom>
            {meeting.title}
          </Typography>
          <Box sx={{ display: 'flex', gap: 2, alignItems: 'center', flexWrap: 'wrap' }}>
            <Typography variant="body2" color="text.secondary">
              {format(new Date(meeting.created_at), 'PPp')}
            </Typography>
            <Chip
              label={`${(meeting.duration / 60).toFixed(1)} minutes`}
              size="small"
              color="primary"
              variant="outlined"
            />
            <Chip
              label={meeting.language?.toUpperCase() || 'N/A'}
              size="small"
              color="secondary"
              variant="outlined"
            />
            {meeting.topics?.length > 0 && (
              <Chip
                label={`${meeting.topics.length} topics`}
                size="small"
                color="info"
                variant="outlined"
              />
            )}
            {meeting.action_items?.length > 0 && (
              <Chip
                label={`${meeting.action_items.length} action items`}
                size="small"
                color="warning"
                variant="outlined"
              />
            )}
          </Box>
        </Box>

        <Box sx={{ display: 'flex', gap: 1 }}>
          <IconButton onClick={fetchMeetingDetails} title="Refresh">
            <RefreshIcon />
          </IconButton>
          <IconButton onClick={handleReanalyze} title="Reanalyze">
            <RefreshIcon color="primary" />
          </IconButton>
          <IconButton onClick={handleDelete} color="error" title="Delete">
            <DeleteIcon />
          </IconButton>
          <Button
            variant="outlined"
            startIcon={<BackIcon />}
            onClick={() => navigate('/meetings')}
          >
            Back
          </Button>
        </Box>
      </Box>

      {/* Main Content - Two Column Layout */}
      <Grid container spacing={3}>
        {/* Left Column - Transcript */}
        <Grid item xs={12} md={6}>
          <TranscriptViewer meeting={meeting} />
        </Grid>

        {/* Right Column - Analysis */}
        <Grid item xs={12} md={6}>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
            {/* Summary Card */}
            <SummaryCard meeting={meeting} />

            {/* Topic Bar Chart */}
            <TopicBarChart topics={meeting.topics} />

            {/* Engagement Timeline */}
            <EngagementTimeline meeting={meeting} />
          </Box>
        </Grid>
      </Grid>
    </Box>
  );
}

export default MeetingDetail;


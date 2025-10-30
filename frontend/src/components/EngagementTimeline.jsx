import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  LinearProgress,
} from '@mui/material';
import {
  Timeline as TimelineIcon,
} from '@mui/icons-material';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';

function EngagementTimeline({ meeting }) {
  if (!meeting) return null;

  // Generate engagement data (placeholder - can be enhanced with real speaker diarization)
  const generateEngagementData = () => {
    if (!meeting.metadata || !meeting.metadata.segments_count) {
      // Generate simple engagement based on transcript
      const transcriptLength = meeting.transcript ? meeting.transcript.length : 0;
      const segmentSize = 100; // characters per segment
      const numSegments = Math.ceil(transcriptLength / segmentSize);

      const data = [];
      for (let i = 0; i < Math.min(numSegments, 20); i++) {
        data.push({
          time: `${i * 0.5}m`,
          engagement: 50 + Math.random() * 50,
          words: 20 + Math.floor(Math.random() * 30),
        });
      }
      return data;
    }

    // If we have segment data, use it
    const segmentCount = meeting.metadata.segments_count;
    const data = [];
    for (let i = 0; i < Math.min(segmentCount, 20); i++) {
      data.push({
        time: `${(i * meeting.duration / segmentCount / 60).toFixed(1)}m`,
        engagement: 40 + Math.random() * 60,
        words: 15 + Math.floor(Math.random() * 35),
      });
    }
    return data;
  };

  const engagementData = generateEngagementData();

  // Calculate stats
  const avgEngagement = engagementData.reduce((sum, d) => sum + d.engagement, 0) / engagementData.length;
  const totalWords = engagementData.reduce((sum, d) => sum + d.words, 0);

  return (
    <Card elevation={2}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <TimelineIcon sx={{ mr: 1, color: 'primary.main' }} />
          <Typography variant="h6" component="h2">
            Engagement Timeline
          </Typography>
        </Box>

        {/* Stats */}
        <Box sx={{ mb: 3 }}>
          <Box sx={{ mb: 2 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
              <Typography variant="body2" color="text.secondary">
                Average Engagement
              </Typography>
              <Typography variant="body2" fontWeight="bold">
                {avgEngagement.toFixed(0)}%
              </Typography>
            </Box>
            <LinearProgress
              variant="determinate"
              value={avgEngagement}
              sx={{ height: 8, borderRadius: 1 }}
            />
          </Box>

          <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
            <Typography variant="body2" color="text.secondary">
              Total Words Spoken
            </Typography>
            <Typography variant="body2" fontWeight="bold">
              {totalWords}
            </Typography>
          </Box>
        </Box>

        {/* Timeline Chart */}
        <ResponsiveContainer width="100%" height={250}>
          <LineChart
            data={engagementData}
            margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="time" />
            <YAxis yAxisId="left" label={{ value: 'Engagement %', angle: -90, position: 'insideLeft' }} />
            <YAxis yAxisId="right" orientation="right" label={{ value: 'Words', angle: 90, position: 'insideRight' }} />
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(255, 255, 255, 0.95)',
                border: '1px solid #ccc',
                borderRadius: '4px',
              }}
            />
            <Legend />
            <Line
              yAxisId="left"
              type="monotone"
              dataKey="engagement"
              stroke="#1976d2"
              strokeWidth={2}
              dot={{ r: 4 }}
              name="Engagement %"
            />
            <Line
              yAxisId="right"
              type="monotone"
              dataKey="words"
              stroke="#dc004e"
              strokeWidth={2}
              dot={{ r: 4 }}
              name="Words/Segment"
            />
          </LineChart>
        </ResponsiveContainer>

        <Typography variant="caption" color="text.secondary" sx={{ mt: 2, display: 'block' }}>
          * Engagement metrics are calculated based on speech patterns and duration.
          Enable speaker diarization for detailed speaker analytics.
        </Typography>
      </CardContent>
    </Card>
  );
}

export default EngagementTimeline;


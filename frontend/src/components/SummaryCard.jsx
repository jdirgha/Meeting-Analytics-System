import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  Stack,
} from '@mui/material';
import {
  Description as DescriptionIcon,
  CheckCircle as CheckCircleIcon,
  Lightbulb as LightbulbIcon,
} from '@mui/icons-material';

function SummaryCard({ meeting }) {
  if (!meeting) return null;

  return (
    <Card elevation={2}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <DescriptionIcon sx={{ mr: 1, color: 'primary.main' }} />
          <Typography variant="h6" component="h2">
            Meeting Summary
          </Typography>
        </Box>

        <Typography variant="body1" paragraph sx={{ lineHeight: 1.7 }}>
          {meeting.summary || 'No summary available'}
        </Typography>

        {/* Action Items */}
        {meeting.action_items && meeting.action_items.length > 0 && (
          <Box sx={{ mt: 3 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
              <CheckCircleIcon sx={{ mr: 1, color: 'success.main', fontSize: 20 }} />
              <Typography variant="subtitle1" fontWeight="bold">
                Action Items ({meeting.action_items.length})
              </Typography>
            </Box>
            <Stack spacing={1}>
              {meeting.action_items.map((item, index) => (
                <Box
                  key={index}
                  sx={{
                    p: 1.5,
                    bgcolor: 'warning.light',
                    borderRadius: 1,
                    borderLeft: 3,
                    borderColor: 'warning.main',
                  }}
                >
                  <Typography variant="body2">{item}</Typography>
                </Box>
              ))}
            </Stack>
          </Box>
        )}

        {/* Key Points */}
        {meeting.key_points && meeting.key_points.length > 0 && (
          <Box sx={{ mt: 3 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
              <LightbulbIcon sx={{ mr: 1, color: 'info.main', fontSize: 20 }} />
              <Typography variant="subtitle1" fontWeight="bold">
                Key Points ({meeting.key_points.length})
              </Typography>
            </Box>
            <Stack spacing={1}>
              {meeting.key_points.map((point, index) => (
                <Box
                  key={index}
                  sx={{
                    p: 1.5,
                    bgcolor: 'success.light',
                    borderRadius: 1,
                    borderLeft: 3,
                    borderColor: 'success.main',
                  }}
                >
                  <Typography variant="body2">{point}</Typography>
                </Box>
              ))}
            </Stack>
          </Box>
        )}

        {/* Metadata */}
        <Box sx={{ mt: 3, display: 'flex', gap: 1, flexWrap: 'wrap' }}>
          <Chip
            label={`Duration: ${(meeting.duration / 60).toFixed(1)} min`}
            size="small"
            color="primary"
            variant="outlined"
          />
          <Chip
            label={`Language: ${(meeting.language || 'N/A').toUpperCase()}`}
            size="small"
            color="secondary"
            variant="outlined"
          />
        </Box>
      </CardContent>
    </Card>
  );
}

export default SummaryCard;


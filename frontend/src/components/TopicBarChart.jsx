import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
} from '@mui/material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import { Label as LabelIcon } from '@mui/icons-material';

const COLORS = ['#1976d2', '#dc004e', '#f57c00', '#388e3c', '#7b1fa2', '#00796b', '#c62828', '#5d4037'];

function TopicBarChart({ topics }) {
  if (!topics || topics.length === 0) {
    return (
      <Card elevation={2}>
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
            <LabelIcon sx={{ mr: 1, color: 'primary.main' }} />
            <Typography variant="h6" component="h2">
              Topic Distribution
            </Typography>
          </Box>
          <Typography variant="body2" color="text.secondary">
            No topics identified
          </Typography>
        </CardContent>
      </Card>
    );
  }

  // Prepare data for chart
  const chartData = topics.map((topic) => ({
    name: topic.name.length > 30 ? topic.name.substring(0, 27) + '...' : topic.name,
    fullName: topic.name,
    count: topic.count,
    keywords: topic.keywords ? topic.keywords.join(', ') : '',
  }));

  return (
    <Card elevation={2}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <LabelIcon sx={{ mr: 1, color: 'primary.main' }} />
          <Typography variant="h6" component="h2">
            Topic Distribution
          </Typography>
        </Box>

        <ResponsiveContainer width="100%" height={300}>
          <BarChart
            data={chartData}
            margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              dataKey="name"
              angle={-45}
              textAnchor="end"
              height={100}
              interval={0}
            />
            <YAxis label={{ value: 'Occurrences', angle: -90, position: 'insideLeft' }} />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const data = payload[0].payload;
                  return (
                    <Box
                      sx={{
                        bgcolor: 'background.paper',
                        p: 2,
                        border: 1,
                        borderColor: 'divider',
                        borderRadius: 1,
                        boxShadow: 2,
                      }}
                    >
                      <Typography variant="subtitle2" fontWeight="bold">
                        {data.fullName}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Occurrences: {data.count}
                      </Typography>
                      {data.keywords && (
                        <Typography variant="caption" display="block" sx={{ mt: 1 }}>
                          Keywords: {data.keywords}
                        </Typography>
                      )}
                    </Box>
                  );
                }
                return null;
              }}
            />
            <Bar dataKey="count" radius={[8, 8, 0, 0]}>
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>

        {/* Topic Legend */}
        <Box sx={{ mt: 2 }}>
          {topics.slice(0, 3).map((topic, index) => (
            <Box key={index} sx={{ mb: 1 }}>
              <Typography variant="caption" fontWeight="bold" display="block">
                {topic.name}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {topic.keywords ? topic.keywords.join(', ') : ''}
              </Typography>
            </Box>
          ))}
        </Box>
      </CardContent>
    </Card>
  );
}

export default TopicBarChart;


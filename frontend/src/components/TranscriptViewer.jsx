import React, { useState } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  TextField,
  InputAdornment,
  Chip,
} from '@mui/material';
import {
  Article as ArticleIcon,
  Search as SearchIcon,
} from '@mui/icons-material';

function TranscriptViewer({ meeting }) {
  const [searchTerm, setSearchTerm] = useState('');

  if (!meeting || !meeting.transcript) {
    return (
      <Card elevation={2}>
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
            <ArticleIcon sx={{ mr: 1, color: 'primary.main' }} />
            <Typography variant="h6" component="h2">
              Transcript
            </Typography>
          </Box>
          <Typography variant="body2" color="text.secondary">
            No transcript available
          </Typography>
        </CardContent>
      </Card>
    );
  }

  const transcript = meeting.transcript;
  const wordCount = transcript.split(/\s+/).length;
  const charCount = transcript.length;

  // Highlight search term
  const getHighlightedText = (text) => {
    if (!searchTerm.trim()) return text;

    const parts = text.split(new RegExp(`(${searchTerm})`, 'gi'));
    return (
      <>
        {parts.map((part, index) =>
          part.toLowerCase() === searchTerm.toLowerCase() ? (
            <mark
              key={index}
              style={{
                backgroundColor: '#ffeb3b',
                padding: '2px 4px',
                borderRadius: '2px',
              }}
            >
              {part}
            </mark>
          ) : (
            <span key={index}>{part}</span>
          )
        )}
      </>
    );
  };

  return (
    <Card elevation={2} sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <CardContent sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <ArticleIcon sx={{ mr: 1, color: 'primary.main' }} />
            <Typography variant="h6" component="h2">
              Transcript
            </Typography>
          </Box>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Chip label={`${wordCount} words`} size="small" variant="outlined" />
            <Chip label={`${charCount} chars`} size="small" variant="outlined" />
          </Box>
        </Box>

        {/* Search */}
        <TextField
          fullWidth
          size="small"
          placeholder="Search in transcript..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          sx={{ mb: 2 }}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <SearchIcon />
              </InputAdornment>
            ),
          }}
        />

        {/* Transcript content */}
        <Box
          sx={{
            flexGrow: 1,
            overflowY: 'auto',
            p: 2,
            bgcolor: 'grey.50',
            borderRadius: 1,
            border: 1,
            borderColor: 'divider',
            maxHeight: '600px',
          }}
        >
          <Typography
            variant="body1"
            component="div"
            sx={{
              lineHeight: 1.8,
              whiteSpace: 'pre-wrap',
              wordWrap: 'break-word',
            }}
          >
            {getHighlightedText(transcript)}
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
}

export default TranscriptViewer;


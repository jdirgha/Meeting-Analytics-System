import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  Alert,
  CircularProgress,
  Chip,
  Stack,
  Paper,
  LinearProgress,
} from '@mui/material';
import {
  Mic as MicIcon,
  Stop as StopIcon,
  Save as SaveIcon,
  FiberManualRecord as RecordIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import apiClient from '../api/client';

function LiveMeeting() {
  const navigate = useNavigate();
  
  const [title, setTitle] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [transcript, setTranscript] = useState([]);
  const [fullTranscript, setFullTranscript] = useState('');
  const [error, setError] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  const [duration, setDuration] = useState(0);
  
  const wsRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioContextRef = useRef(null);
  const streamRef = useRef(null);
  const durationIntervalRef = useRef(null);
  const meetingIdRef = useRef(`live_${Date.now()}`);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopRecording();
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  const startRecording = async () => {
    try {
      setError(null);
      
      if (!title.trim()) {
        setError('Please enter a meeting title');
        return;
      }
      
      // Request microphone access
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: 1,
          sampleRate: 16000,
          echoCancellation: true,
          noiseSuppression: true,
        }
      });
      
      streamRef.current = stream;
      
      // Create WebSocket connection through the proxy
      const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const wsHost = process.env.NODE_ENV === 'production' 
        ? window.location.host 
        : window.location.host; // Vite proxy will handle the forwarding
      const wsUrl = `${wsProtocol}//${wsHost}/ws/live/${meetingIdRef.current}`;
      
      console.log('Connecting to WebSocket:', wsUrl);
      wsRef.current = new WebSocket(wsUrl);
      
      wsRef.current.onopen = () => {
        console.log('✅ WebSocket connected successfully');
        setConnectionStatus('connected');
        setError(null);
      };
      
      wsRef.current.onmessage = (event) => {
        const message = JSON.parse(event.data);
        console.log('📨 Received:', message);
        handleWebSocketMessage(message);
      };
      
      wsRef.current.onerror = (error) => {
        console.error('❌ WebSocket error:', error);
        setError('WebSocket connection failed. Make sure the backend is running on port 8000.');
        setConnectionStatus('error');
      };
      
      wsRef.current.onclose = (event) => {
        console.log('🔌 WebSocket closed:', event.code, event.reason);
        setConnectionStatus('disconnected');
        if (event.code !== 1000) {
          setError(`Connection closed unexpectedly (code: ${event.code})`);
        }
      };
      
      // Create AudioContext for processing
      audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)({
        sampleRate: 16000
      });
      
      // Create MediaRecorder
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm',
      });
      
      mediaRecorderRef.current = mediaRecorder;
      
      // Handle audio data
      mediaRecorder.ondataavailable = async (event) => {
        if (event.data.size > 0 && wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
          // Convert blob to base64
          const reader = new FileReader();
          reader.onloadend = () => {
            const base64data = reader.result.split(',')[1];
            
            // Send audio chunk to backend
            wsRef.current.send(JSON.stringify({
              type: 'audio_chunk',
              data: base64data,
              sample_rate: 16000,
              timestamp: Date.now()
            }));
          };
          reader.readAsDataURL(event.data);
        }
      };
      
      // Start recording with small chunks (100ms)
      mediaRecorder.start(100);
      
      setIsRecording(true);
      setTranscript([]);
      setFullTranscript('');
      setDuration(0);
      
      // Start duration counter
      durationIntervalRef.current = setInterval(() => {
        setDuration(prev => prev + 1);
      }, 1000);
      
    } catch (err) {
      console.error('Error starting recording:', err);
      setError(`Failed to start recording: ${err.message}`);
    }
  };

  const stopRecording = async () => {
    try {
      setIsProcessing(true);
      
      // Stop media recorder
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
        mediaRecorderRef.current.stop();
      }
      
      // Stop all tracks
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
      
      // Stop duration counter
      if (durationIntervalRef.current) {
        clearInterval(durationIntervalRef.current);
      }
      
      // Send stop signal to backend
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({
          type: 'stop_recording'
        }));
      }
      
      setIsRecording(false);
      
    } catch (err) {
      console.error('Error stopping recording:', err);
      setError(`Failed to stop recording: ${err.message}`);
      setIsProcessing(false);
    }
  };

  const handleWebSocketMessage = (message) => {
    console.log('Received message:', message);
    
    switch (message.type) {
      case 'connected':
        console.log('Connected to live transcription');
        break;
        
      case 'transcript_segment':
        // Add new transcript segment
        const segment = message.data;
        setTranscript(prev => [...prev, segment]);
        break;
        
      case 'recording_complete':
        // Recording finished, received full transcript
        const data = message.data;
        setFullTranscript(data.full_transcript);
        setTranscript(data.segments);
        setIsProcessing(false);
        console.log('Recording complete:', data);
        break;
        
      case 'error':
        setError(message.message);
        setIsProcessing(false);
        break;
        
      default:
        console.log('Unknown message type:', message.type);
    }
  };

  const saveMeeting = async () => {
    try {
      setIsProcessing(true);
      setError(null);
      
      const formData = new FormData();
      formData.append('title', title);
      formData.append('transcript', fullTranscript || transcript.map(s => s.text).join(' '));
      formData.append('segments', JSON.stringify(transcript));
      formData.append('duration', duration);
      formData.append('language', 'en');
      
      const response = await apiClient.post('/api/v1/meetings/live/save', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        }
      });
      
      if (response.data.success) {
        // Navigate to the saved meeting
        navigate(`/meetings/${response.data.data.id}`);
      }
      
    } catch (err) {
      console.error('Error saving meeting:', err);
      setError(`Failed to save meeting: ${err.message}`);
    } finally {
      setIsProcessing(false);
    }
  };

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom sx={{ mb: 3, fontWeight: 700 }}>
        Live Meeting Recording
      </Typography>

      <Stack spacing={3}>
        {/* Title Input */}
        <Card sx={{ borderRadius: 3 }}>
          <CardContent>
            <TextField
              fullWidth
              label="Meeting Title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              disabled={isRecording}
              placeholder="Enter meeting title..."
              variant="outlined"
            />
          </CardContent>
        </Card>

        {/* Recording Controls */}
        <Card sx={{ borderRadius: 3 }}>
          <CardContent>
            <Stack spacing={2}>
              {/* Status */}
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  {isRecording && (
                    <Chip
                      icon={<RecordIcon />}
                      label="Recording"
                      color="error"
                      sx={{
                        animation: 'pulse 1.5s ease-in-out infinite',
                        '@keyframes pulse': {
                          '0%, 100%': { opacity: 1 },
                          '50%': { opacity: 0.6 },
                        },
                      }}
                    />
                  )}
                  <Chip
                    label={connectionStatus === 'connected' ? 'Connected' : 
                           connectionStatus === 'error' ? 'Connection Error' : 'Disconnected'}
                    color={connectionStatus === 'connected' ? 'success' : 
                           connectionStatus === 'error' ? 'error' : 'default'}
                    size="small"
                  />
                </Box>
                
                {isRecording && (
                  <Typography variant="h6" sx={{ fontWeight: 600 }}>
                    {formatDuration(duration)}
                  </Typography>
                )}
              </Box>

              {/* Control Buttons */}
              <Stack direction="row" spacing={2}>
                {!isRecording ? (
                  <Button
                    variant="contained"
                    startIcon={<MicIcon />}
                    onClick={startRecording}
                    disabled={isProcessing || !title.trim()}
                    size="large"
                    sx={{
                      background: 'linear-gradient(135deg, #6B8DD6 0%, #9BB4E8 100%)',
                      '&:hover': {
                        background: 'linear-gradient(135deg, #4A6FB5 0%, #6B8DD6 100%)',
                      },
                    }}
                  >
                    Start Recording
                  </Button>
                ) : (
                  <Button
                    variant="contained"
                    color="error"
                    startIcon={<StopIcon />}
                    onClick={stopRecording}
                    disabled={isProcessing}
                    size="large"
                  >
                    Stop Recording
                  </Button>
                )}

                {!isRecording && transcript.length > 0 && (
                  <Button
                    variant="contained"
                    color="success"
                    startIcon={<SaveIcon />}
                    onClick={saveMeeting}
                    disabled={isProcessing}
                    size="large"
                  >
                    Save Meeting
                  </Button>
                )}
              </Stack>

              {isProcessing && (
                <Box>
                  <LinearProgress />
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    Processing...
                  </Typography>
                </Box>
              )}
            </Stack>
          </CardContent>
        </Card>

        {/* Error Display */}
        {error && (
          <Alert severity="error" onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {/* Live Transcript */}
        {transcript.length > 0 && (
          <Card sx={{ borderRadius: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                Live Transcript
              </Typography>
              <Paper
                sx={{
                  p: 2,
                  maxHeight: 400,
                  overflowY: 'auto',
                  backgroundColor: 'rgba(107, 141, 214, 0.05)',
                  borderRadius: 2,
                }}
              >
                {transcript.map((segment, index) => (
                  <Box key={index} sx={{ mb: 2 }}>
                    <Typography
                      variant="caption"
                      color="text.secondary"
                      sx={{ display: 'block', mb: 0.5 }}
                    >
                      {formatDuration(Math.floor(segment.start))} - {formatDuration(Math.floor(segment.end))}
                      {segment.is_final && (
                        <Chip label="Final" size="small" color="success" sx={{ ml: 1, height: 16 }} />
                      )}
                    </Typography>
                    <Typography variant="body1">
                      {segment.text}
                    </Typography>
                  </Box>
                ))}
                {isRecording && (
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 2 }}>
                    <CircularProgress size={16} />
                    <Typography variant="body2" color="text.secondary">
                      Listening...
                    </Typography>
                  </Box>
                )}
              </Paper>
            </CardContent>
          </Card>
        )}

        {/* Instructions */}
        {!isRecording && transcript.length === 0 && (
          <Card sx={{ borderRadius: 3, backgroundColor: 'rgba(107, 141, 214, 0.05)' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                How it works
              </Typography>
              <Typography variant="body2" color="text.secondary" paragraph>
                1. Enter a title for your meeting
              </Typography>
              <Typography variant="body2" color="text.secondary" paragraph>
                2. Click "Start Recording" and allow microphone access
              </Typography>
              <Typography variant="body2" color="text.secondary" paragraph>
                3. Speak naturally - the transcript will appear in real-time
              </Typography>
              <Typography variant="body2" color="text.secondary" paragraph>
                4. Click "Stop Recording" when finished
              </Typography>
              <Typography variant="body2" color="text.secondary">
                5. Save your meeting to generate analytics, summaries, and topics
              </Typography>
            </CardContent>
          </Card>
        )}
      </Stack>
    </Box>
  );
}

export default LiveMeeting;


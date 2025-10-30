"""
WebSocket handler for real-time transcript streaming and live audio.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set, Optional
import logging
import json
import asyncio
import base64
import io
import wave
import tempfile
import os
from pathlib import Path

logger = logging.getLogger(__name__)

router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""
    
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, meeting_id: str):
        """Connect a client to a meeting stream."""
        await websocket.accept()
        
        if meeting_id not in self.active_connections:
            self.active_connections[meeting_id] = set()
        
        self.active_connections[meeting_id].add(websocket)
        logger.info(f"Client connected to meeting {meeting_id}. "
                   f"Total connections: {len(self.active_connections[meeting_id])}")
    
    def disconnect(self, websocket: WebSocket, meeting_id: str):
        """Disconnect a client from a meeting stream."""
        if meeting_id in self.active_connections:
            self.active_connections[meeting_id].discard(websocket)
            
            # Clean up empty meeting rooms
            if not self.active_connections[meeting_id]:
                del self.active_connections[meeting_id]
            
            logger.info(f"Client disconnected from meeting {meeting_id}")
    
    async def broadcast(self, meeting_id: str, message: dict):
        """Broadcast a message to all clients in a meeting."""
        if meeting_id not in self.active_connections:
            return
        
        disconnected = set()
        
        for connection in self.active_connections[meeting_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.add(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection, meeting_id)
    
    async def send_personal(self, websocket: WebSocket, message: dict):
        """Send a message to a specific client."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")


# Global connection manager
manager = ConnectionManager()


@router.websocket("/transcribe/{meeting_id}")
async def websocket_transcribe(websocket: WebSocket, meeting_id: str):
    """
    WebSocket endpoint for real-time transcription streaming.
    
    Clients can connect to receive real-time transcript updates
    as audio is being processed.
    
    Message format (sent to client):
    {
        "type": "transcript_segment",
        "meeting_id": "xxx",
        "data": {
            "text": "segment text",
            "start": 0.0,
            "end": 5.0
        }
    }
    """
    await manager.connect(websocket, meeting_id)
    
    try:
        # Send initial connection confirmation
        await manager.send_personal(websocket, {
            "type": "connected",
            "meeting_id": meeting_id,
            "message": "Connected to transcript stream"
        })
        
        # Keep connection alive and listen for messages
        while True:
            try:
                # Receive messages from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                msg_type = message.get("type")
                
                if msg_type == "ping":
                    # Respond to ping
                    await manager.send_personal(websocket, {
                        "type": "pong",
                        "timestamp": message.get("timestamp")
                    })
                
                elif msg_type == "transcript_segment":
                    # Broadcast transcript segment to all connected clients
                    await manager.broadcast(meeting_id, {
                        "type": "transcript_segment",
                        "meeting_id": meeting_id,
                        "data": message.get("data")
                    })
                
                elif msg_type == "transcript_complete":
                    # Notify all clients that transcription is complete
                    await manager.broadcast(meeting_id, {
                        "type": "transcript_complete",
                        "meeting_id": meeting_id,
                        "message": "Transcription completed"
                    })
                
                else:
                    logger.warning(f"Unknown message type: {msg_type}")
                
            except json.JSONDecodeError:
                logger.error("Invalid JSON received from client")
                await manager.send_personal(websocket, {
                    "type": "error",
                    "message": "Invalid JSON format"
                })
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, meeting_id)
        logger.info(f"Client disconnected from meeting {meeting_id}")
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket, meeting_id)


@router.websocket("/status")
async def websocket_status(websocket: WebSocket):
    """
    WebSocket endpoint for general status updates.
    
    Clients can connect to receive system-wide notifications.
    """
    await websocket.accept()
    
    try:
        # Send initial status
        await websocket.send_json({
            "type": "status",
            "status": "connected",
            "message": "Connected to status stream"
        })
        
        # Keep connection alive
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message.get("type") == "ping":
                    await websocket.send_json({
                        "type": "pong",
                        "timestamp": message.get("timestamp")
                    })
            
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON format"
                })
    
    except WebSocketDisconnect:
        logger.info("Client disconnected from status stream")
    
    except Exception as e:
        logger.error(f"WebSocket status error: {e}")


async def send_transcript_update(meeting_id: str, segment: dict):
    """
    Helper function to send transcript updates to connected clients.
    
    Args:
        meeting_id: Meeting ID
        segment: Transcript segment data
    """
    await manager.broadcast(meeting_id, {
        "type": "transcript_segment",
        "meeting_id": meeting_id,
        "data": segment
    })


async def send_completion_notification(meeting_id: str):
    """
    Helper function to notify clients that transcription is complete.
    
    Args:
        meeting_id: Meeting ID
    """
    await manager.broadcast(meeting_id, {
        "type": "transcript_complete",
        "meeting_id": meeting_id,
        "message": "Transcription completed successfully"
    })


@router.websocket("/live/{meeting_id}")
async def websocket_live_transcribe(websocket: WebSocket, meeting_id: str):
    """
    WebSocket endpoint for live audio streaming and real-time transcription.
    
    Receives audio chunks from the client, buffers them, and processes with Whisper.
    Sends back transcript segments as they're generated.
    
    Message format (from client):
    {
        "type": "audio_chunk",
        "data": "base64_encoded_audio",
        "sample_rate": 16000,
        "timestamp": 123456789
    }
    
    Message format (to client):
    {
        "type": "transcript_segment",
        "data": {
            "text": "segment text",
            "start": 0.0,
            "end": 5.0,
            "is_final": false
        }
    }
    """
    from backend.services.transcribe import get_transcriber
    
    await manager.connect(websocket, meeting_id)
    
    # Audio buffer for accumulating chunks
    audio_buffer = io.BytesIO()
    chunk_count = 0
    total_duration = 0.0
    full_transcript = []
    
    # Processing parameters
    CHUNK_SIZE = 5  # Process every N seconds of audio
    sample_rate = 16000
    
    try:
        # Send initial connection confirmation
        await manager.send_personal(websocket, {
            "type": "connected",
            "meeting_id": meeting_id,
            "message": "Connected to live transcription stream"
        })
        
        transcriber = get_transcriber()
        
        # Keep connection alive and process audio
        while True:
            try:
                # Receive message from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                msg_type = message.get("type")
                
                if msg_type == "audio_chunk":
                    # Decode base64 audio data
                    audio_data = base64.b64decode(message.get("data", ""))
                    sample_rate = message.get("sample_rate", 16000)
                    
                    # Add to buffer
                    audio_buffer.write(audio_data)
                    chunk_count += 1
                    
                    # Calculate duration (assuming 16-bit PCM)
                    bytes_per_sample = 2  # 16-bit = 2 bytes
                    duration = len(audio_data) / (sample_rate * bytes_per_sample)
                    total_duration += duration
                    
                    logger.info(f"Received audio chunk {chunk_count}, total duration: {total_duration:.2f}s")
                    
                    # Process when we have enough audio (every CHUNK_SIZE seconds)
                    if total_duration >= CHUNK_SIZE:
                        # Save buffer to temporary file
                        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                            temp_path = temp_file.name
                            
                            # Write WAV file
                            audio_buffer.seek(0)
                            with wave.open(temp_file, 'wb') as wav_file:
                                wav_file.setnchannels(1)  # Mono
                                wav_file.setsampwidth(2)  # 16-bit
                                wav_file.setframerate(sample_rate)
                                wav_file.writeframes(audio_buffer.read())
                        
                        try:
                            # Transcribe the chunk
                            result = await asyncio.to_thread(
                                transcriber.transcribe_audio,
                                temp_path
                            )
                            
                            # Send transcript segment to client
                            for segment in result.get('segments', []):
                                segment_data = {
                                    "text": segment['text'],
                                    "start": segment['start'],
                                    "end": segment['end'],
                                    "is_final": False
                                }
                                full_transcript.append(segment_data)
                                
                                await manager.send_personal(websocket, {
                                    "type": "transcript_segment",
                                    "meeting_id": meeting_id,
                                    "data": segment_data
                                })
                            
                            logger.info(f"Processed chunk: {result.get('text', '')[:100]}...")
                        
                        except Exception as e:
                            logger.error(f"Error transcribing audio chunk: {e}")
                            await manager.send_personal(websocket, {
                                "type": "error",
                                "message": f"Transcription error: {str(e)}"
                            })
                        
                        finally:
                            # Clean up temp file
                            if os.path.exists(temp_path):
                                os.unlink(temp_path)
                        
                        # Reset buffer for next chunk
                        audio_buffer = io.BytesIO()
                        total_duration = 0.0
                
                elif msg_type == "stop_recording":
                    # Process any remaining audio in buffer
                    if audio_buffer.tell() > 0:
                        logger.info("Processing final audio chunk...")
                        
                        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                            temp_path = temp_file.name
                            
                            audio_buffer.seek(0)
                            with wave.open(temp_file, 'wb') as wav_file:
                                wav_file.setnchannels(1)
                                wav_file.setsampwidth(2)
                                wav_file.setframerate(sample_rate)
                                wav_file.writeframes(audio_buffer.read())
                        
                        try:
                            result = await asyncio.to_thread(
                                transcriber.transcribe_audio,
                                temp_path
                            )
                            
                            for segment in result.get('segments', []):
                                segment_data = {
                                    "text": segment['text'],
                                    "start": segment['start'],
                                    "end": segment['end'],
                                    "is_final": True
                                }
                                full_transcript.append(segment_data)
                                
                                await manager.send_personal(websocket, {
                                    "type": "transcript_segment",
                                    "meeting_id": meeting_id,
                                    "data": segment_data
                                })
                        
                        except Exception as e:
                            logger.error(f"Error transcribing final chunk: {e}")
                        
                        finally:
                            if os.path.exists(temp_path):
                                os.unlink(temp_path)
                    
                    # Send complete transcript
                    full_text = " ".join([seg["text"] for seg in full_transcript])
                    
                    await manager.send_personal(websocket, {
                        "type": "recording_complete",
                        "meeting_id": meeting_id,
                        "data": {
                            "full_transcript": full_text,
                            "segments": full_transcript,
                            "duration": sum([seg["end"] - seg["start"] for seg in full_transcript])
                        }
                    })
                    
                    logger.info(f"Live recording completed. Total segments: {len(full_transcript)}")
                    break
                
                elif msg_type == "ping":
                    await manager.send_personal(websocket, {
                        "type": "pong",
                        "timestamp": message.get("timestamp")
                    })
                
                else:
                    logger.warning(f"Unknown message type: {msg_type}")
            
            except json.JSONDecodeError:
                logger.error("Invalid JSON received from client")
                await manager.send_personal(websocket, {
                    "type": "error",
                    "message": "Invalid JSON format"
                })
    
    except WebSocketDisconnect:
        manager.disconnect(websocket, meeting_id)
        logger.info(f"Client disconnected from live meeting {meeting_id}")
    
    except Exception as e:
        logger.error(f"WebSocket live transcribe error: {e}")
        manager.disconnect(websocket, meeting_id)


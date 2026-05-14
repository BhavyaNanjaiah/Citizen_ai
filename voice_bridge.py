#!/usr/bin/env python3
"""Local WebSocket bridge for Sarvam STT/TTS live Q&A."""

from __future__ import annotations

import asyncio
import base64
import json
import uuid
from typing import Any

import websockets
from sarvamai import SarvamAI

from aarogya_module1 import Session, handle_input


HOST = "127.0.0.1"
PORT = 8002
SESSIONS: dict[str, Session] = {}


def model_to_dict(value: Any) -> Any:
    if hasattr(value, "dict"):
        return value.dict()
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if isinstance(value, dict):
        return value
    return value


def find_first(value: Any, names: set[str]) -> str:
    value = model_to_dict(value)
    if isinstance(value, dict):
        for key, item in value.items():
            if key in names and isinstance(item, str) and item.strip():
                return item.strip()
            found = find_first(item, names)
            if found:
                return found
    elif isinstance(value, list):
        for item in value:
            found = find_first(item, names)
            if found:
                return found
    return ""


def transcribe_with_sarvam(api_key: str, language_code: str, chunks: list[str]) -> str:
    client = SarvamAI(api_subscription_key=api_key)
    transcript = ""
    with client.speech_to_text_streaming.connect(
        language_code=language_code or "en-IN",
        model="saaras:v3",
        mode="transcribe",
        sample_rate="16000",
        input_audio_codec="pcm_s16le",
        high_vad_sensitivity="true",
        vad_signals="true",
        flush_signal="true",
    ) as socket:
        for chunk in chunks:
            if chunk:
                socket.transcribe(chunk, encoding="pcm_s16le", sample_rate=16000)
        socket.flush()
        for _ in range(12):
            message = socket.recv()
            candidate = find_first(message, {"transcript", "text", "transcription"})
            if candidate:
                transcript = candidate
            event_type = find_first(message, {"event_type", "type", "signal_type"})
            if transcript and any(flag in event_type.lower() for flag in ["final", "end", "flush"]):
                break
            if transcript:
                break
    return transcript


def transcribe_with_http(api_key: str, language_code: str, chunks: list[str]) -> str:
    import io
    import wave

    import requests

    pcm = b"".join(base64.b64decode(chunk) for chunk in chunks)
    wav_buffer = io.BytesIO()
    with wave.open(wav_buffer, "wb") as wav:
      wav.setnchannels(1)
      wav.setsampwidth(2)
      wav.setframerate(16000)
      wav.writeframes(pcm)
    wav_buffer.seek(0)

    response = requests.post(
        "https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": api_key},
        data={"model": "saaras:v3", "mode": "transcribe", "language_code": language_code or "en-IN"},
        files={"file": ("live-question.wav", wav_buffer, "audio/wav")},
        timeout=45,
    )
    response.raise_for_status()
    result = response.json()
    return result.get("transcript") or result.get("text") or ""


def tts_with_sarvam(api_key: str, text: str, language_code: str, speaker: str) -> str:
    client = SarvamAI(api_subscription_key=api_key)
    audio_parts: list[str] = []
    with client.text_to_speech_streaming.connect(
        model="bulbul:v3",
        send_completion_event="true",
    ) as socket:
        socket.configure(
            target_language_code=language_code or "en-IN",
            speaker=speaker or "anushka",
            output_audio_codec="mp3",
            output_audio_bitrate="128k",
            enable_preprocessing=True,
            min_buffer_size=40,
            max_chunk_length=180,
        )
        socket.convert(text)
        socket.flush()
        for _ in range(30):
            message = socket.recv()
            audio = find_first(message, {"audio", "data", "audio_data"})
            if audio:
                audio_parts.append(audio)
            event_type = find_first(message, {"event_type", "type", "signal_type"})
            if any(flag in event_type.lower() for flag in ["complete", "completed", "end"]):
                break
    if not audio_parts:
        return ""
    return base64.b64encode(b"".join(base64.b64decode(part) for part in audio_parts)).decode("ascii")


def answer_from_database(session_id: str, transcript: str) -> str:
    session = SESSIONS.setdefault(session_id, Session(session_id=session_id))
    return handle_input(session, transcript)


async def handle_voice(websocket: websockets.ServerConnection) -> None:
    async for raw_message in websocket:
        try:
            payload = json.loads(raw_message)
            if payload.get("type") != "utterance":
                await websocket.send(json.dumps({"type": "error", "error": "Unsupported message type"}))
                continue

            api_key = str(payload.get("apiKey", "")).strip()
            if not api_key:
                await websocket.send(json.dumps({"type": "error", "error": "Missing Sarvam API key"}))
                continue

            session_id = str(payload.get("sessionId") or uuid.uuid4())
            language_code = str(payload.get("languageCode") or "en-IN")
            speaker = str(payload.get("speaker") or "anushka")
            chunks = [str(chunk) for chunk in payload.get("chunks", []) if chunk]
            if not chunks:
                await websocket.send(json.dumps({"type": "error", "error": "No audio received"}))
                continue

            await websocket.send(json.dumps({"type": "status", "message": "Transcribing with Sarvam WebSocket..."}))
            try:
                transcript = await asyncio.wait_for(
                    asyncio.to_thread(transcribe_with_sarvam, api_key, language_code, chunks),
                    timeout=30,
                )
            except Exception as error:  # noqa: BLE001 - fallback is intentional for live demo reliability.
                await websocket.send(json.dumps({"type": "status", "message": f"WebSocket STT fallback: {error}"}))
                transcript = await asyncio.wait_for(
                    asyncio.to_thread(transcribe_with_http, api_key, language_code, chunks),
                    timeout=50,
                )
            if not transcript:
                await websocket.send(json.dumps({"type": "error", "error": "Sarvam STT returned no transcript"}))
                continue

            await websocket.send(json.dumps({"type": "transcript", "text": transcript}))
            answer = answer_from_database(session_id, transcript)
            await websocket.send(json.dumps({"type": "answer", "text": answer}))

            await websocket.send(json.dumps({"type": "status", "message": "Speaking with Sarvam TTS WebSocket..."}))
            audio = await asyncio.to_thread(tts_with_sarvam, api_key, answer, language_code, speaker)
            await websocket.send(json.dumps({"type": "audio", "audio": audio, "mimeType": "audio/mpeg"}))
            await websocket.send(json.dumps({"type": "done"}))
        except Exception as error:  # noqa: BLE001 - bridge must report all runtime failures to UI.
            await websocket.send(json.dumps({"type": "error", "error": str(error)}))


async def main() -> None:
    async with websockets.serve(handle_voice, HOST, PORT, max_size=12 * 1024 * 1024):
        print(f"Aarogya voice bridge running at ws://{HOST}:{PORT}/voice")
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())

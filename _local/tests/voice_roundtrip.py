"""Teste de voz de ponta a ponta DENTRO do container do backend (tem httpx).

Kokoro sintetiza frases em mandarim -> Whisper transcreve -> compara.
Uso: docker cp _local/tests/voice_roundtrip.py freelingo-backend:/tmp/ &&
     docker exec -e PYTHONIOENCODING=utf-8 freelingo-backend python /tmp/voice_roundtrip.py
"""

import os
import sys
import time

import httpx

TTS = os.environ.get("TTS_BASE_URL", "http://kokoro:8880")
STT = os.environ.get("STT_BASE_URL", "http://whisper:9000")
VOICE = os.environ.get("TTS_VOICE", "zf_xiaoxiao")
PHRASES = ["你好", "谢谢", "再见", "我是学生", "我是巴西人"]


def synth(text: str) -> bytes:
    r = httpx.post(
        f"{TTS}/v1/audio/speech",
        json={"model": "kokoro", "input": text, "voice": VOICE, "response_format": "wav"},
        timeout=180,
    )
    r.raise_for_status()
    return r.content


def transcribe(wav: bytes) -> str:
    r = httpx.post(
        f"{STT}/asr",
        params={"task": "transcribe", "language": "zh", "output": "json"},
        files={"audio_file": ("a.wav", wav, "audio/wav")},
        timeout=300,
    )
    r.raise_for_status()
    return r.json().get("text", "").strip()


def main() -> int:
    ok = 0
    for p in PHRASES:
        t0 = time.time()
        wav = synth(p)
        t1 = time.time()
        text = transcribe(wav)
        t2 = time.time()
        same = text.replace("，", "").replace("。", "").replace(" ", "") == p
        ok += same
        print(f"{p!r:12} -> {text!r:18} {'OK ' if same else 'DIF'} wav={len(wav)}B tts={t1-t0:.1f}s stt={t2-t1:.1f}s")
    print(f"resultado: {ok}/{len(PHRASES)} idênticas")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

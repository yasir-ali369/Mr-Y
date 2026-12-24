"""English narration. voice id = "edge:<MicrosoftVoice>" or "kokoro:<voice>".
python tools/tts.py videos/<slug>            -> videos/<slug>/voice/NNN.wav (44.1 kHz mono, levelled)
python tools/tts.py --samples                -> samples/<voice>.mp3 for every voice in SAMPLE_VOICES"""
import asyncio
import json
import subprocess
import sys
from pathlib import Path

SAMPLE_VOICES = [
    "kokoro:am_michael", "kokoro:am_fenrir", "kokoro:am_onyx", "kokoro:bm_george", "kokoro:bm_lewis",
    "edge:en-US-AndrewNeural", "edge:en-US-BrianNeural", "edge:en-US-ChristopherNeural", "edge:en-GB-RyanNeural",
]
SAMPLE_TEXT = ("What if you fell into a black hole? What would you see, and would anything of you survive? "
               "First, you would cross the event horizon. This is the point of no return. "
               "Past this line, not even light can escape.")
# warm, slightly deeper voice: gentle low-shelf boost + leveller (same loudness every line)
FX = "highpass=f=60,bass=g=3:f=120,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120,loudnorm=I=-18:TP=-2:LRA=7"
_kokoro = {}


def synth(voice, text, out_wav, speed=1.0):
    eng, name = voice.split(":", 1)
    raw = Path(str(out_wav) + ".raw.wav")
    if eng == "edge":
        import edge_tts
        mp3 = Path(str(out_wav) + ".mp3")
        rate = f"{int(round((speed - 1) * 100)):+d}%"

        async def run():
            words = []
            com = edge_tts.Communicate(text, name, rate=rate, boundary="WordBoundary")
            with open(mp3, "wb") as f:
                async for ch in com.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        words.append([ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7])
            return words
        import time
        for attempt in range(6):                  # the service sometimes drops a connection: retry with backoff
            try:
                words = asyncio.run(run())
                break
            except Exception as e:
                if attempt == 5:
                    raise
                print(f"  retry {attempt + 1} after: {type(e).__name__}", flush=True)
                time.sleep(5 * (attempt + 1))
        # word timings (seconds from the start of the line) -> captions + animation cues stay in sync
        Path(str(out_wav).replace(".wav", ".words.json")).write_text(json.dumps(words))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), str(raw)], check=True)
        mp3.unlink()
    else:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
        lang = "b" if name.startswith("b") else "a"
        if lang not in _kokoro:
            _kokoro[lang] = KPipeline(lang_code=lang)
        parts = [a for _, _, a in _kokoro[lang](text, voice=name, speed=speed)]
        sf.write(str(raw), np.concatenate(parts), 24000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", FX, "-ar", "44100", "-ac", "1",
                    str(out_wav)], check=True)
    raw.unlink()


def main():
    if "--samples" in sys.argv:
        out = Path("samples")
        out.mkdir(exist_ok=True)
        for v in SAMPLE_VOICES:
            wav = out / (v.replace(":", "_") + ".wav")
            try:
                synth(v, SAMPLE_TEXT, wav)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "160k",
                                str(wav.with_suffix(".mp3"))], check=True)
                wav.unlink()
                print("ok", v)
            except Exception as e:      # one failing engine must not stop the others
                print("FAILED", v, e)
        return
    vdir = Path(sys.argv[1])
    video = json.loads((vdir / "video.json").read_text(encoding="utf-8"))
    voice, speed = video["voice"], video.get("speed", 1.0)
    (vdir / "voice").mkdir(exist_ok=True)
    for i, ln in enumerate(video["lines"]):
        synth(voice, ln["say"], vdir / "voice" / f"{i:03d}.wav", speed)
        print(f"line {i} ok")


if __name__ == "__main__":
    main()

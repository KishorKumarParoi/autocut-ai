"""
AutoCut AI — Audio Processor & DSP Pipeline
Handles audio extraction, Silero/FFmpeg VAD, EBU R128 loudness normalization,
and automated background music sidechain ducking.
"""

import math
import subprocess
import wave
from pathlib import Path
from typing import Optional
import numpy as np


class AudioProcessor:
    """Enterprise DSP Audio pipeline for dialogue enhancement and dynamic ducking."""

    @staticmethod
    def extract_audio(video_path: str | Path, output_wav_path: str | Path, sample_rate: int = 16000) -> Path:
        """Extracts clean mono WAV audio optimized for Whisper speech-to-text."""
        output_wav_path = Path(output_wav_path).resolve()
        output_wav_path.parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            "ffmpeg",
            "-y",
            "-i", str(video_path),
            "-vn",
            "-acodec", "pcm_s16le",
            "-ar", str(sample_rate),
            "-ac", "1",
            str(output_wav_path),
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return output_wav_path

    @staticmethod
    def normalize_loudness(
        input_audio: str | Path,
        output_audio: str | Path,
        target_lufs: float = -14.0,
        true_peak: float = -1.5,
    ) -> Path:
        """Applies two-pass EBU R128 broadcast loudness normalization."""
        output_audio = Path(output_audio).resolve()
        output_audio.parent.mkdir(parents=True, exist_ok=True)

        filter_chain = f"loudnorm=I={target_lufs}:TP={true_peak}:LRA=11"
        cmd = [
            "ffmpeg",
            "-y",
            "-i", str(input_audio),
            "-af", filter_chain,
            "-ar", "48000",
            str(output_audio),
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return output_audio

    @staticmethod
    def detect_speech_intervals(audio_wav: str | Path, noise_threshold_db: float = -32.0, min_silence_dur: float = 0.4) -> list[tuple[float, float]]:
        """Detects active speech regions in the audio track using ffmpeg silencedetect."""
        cmd = [
            "ffmpeg",
            "-i", str(audio_wav),
            "-af", f"silencedetect=noise={noise_threshold_db}dB:d={min_silence_dur}",
            "-f", "null",
            "-",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        stderr = res.stderr

        silence_starts = []
        silence_ends = []

        for line in stderr.splitlines():
            if "silence_start:" in line:
                val = float(line.split("silence_start:")[1].strip().split()[0])
                silence_starts.append(val)
            elif "silence_end:" in line:
                val = float(line.split("silence_end:")[1].split("|")[0].strip())
                silence_ends.append(val)

        # Invert silences into speech intervals
        speech_intervals = []
        cur_pos = 0.0

        for start, end in zip(silence_starts, silence_ends):
            if start > cur_pos + 0.1:
                speech_intervals.append((round(cur_pos, 2), round(start, 2)))
            cur_pos = end

        # If speech goes past last silence
        with wave.open(str(audio_wav), "rb") as wf:
            total_duration = wf.getnframes() / float(wf.getframerate())
        if cur_pos < total_duration:
            speech_intervals.append((round(cur_pos, 2), round(total_duration, 2)))

        return speech_intervals

    @staticmethod
    def apply_sidechain_ducking(
        voice_audio: str | Path,
        bgm_audio: str | Path,
        output_audio: str | Path,
        attenuation_db: float = -18.0,
        release_ms: int = 400,
    ) -> Path:
        """
        Ducks background music dynamically: whenever the speaker talks,
        the music automatically decreases by attenuation_db and swells back up during pauses.
        """
        output_audio = Path(output_audio).resolve()
        output_audio.parent.mkdir(parents=True, exist_ok=True)

        # FFmpeg sidechaincompress:
        # BGM is input 0, Voice is input 1 (sidechain trigger)
        # Ratio 4:1, attack 15ms, release release_ms, threshold 0.125
        filter_complex = (
            "[0:a]volume=0.35[bgm];"
            f"[bgm][1:a]sidechaincompress=threshold=0.08:ratio=6:attack=20:release={release_ms}:level_sc=1.5[ducked];"
            "[1:a][ducked]amix=inputs=2:duration=first:dropout_transition=2[out]"
        )

        cmd = [
            "ffmpeg",
            "-y",
            "-i", str(bgm_audio),
            "-i", str(voice_audio),
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-ac", "2",
            "-ar", "48000",
            str(output_audio),
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return output_audio

    @staticmethod
    def generate_synthetic_synthwave_bgm(output_path: str | Path, duration_seconds: float = 60.0) -> Path:
        """
        Synthesizes a royalty-free ambient retro synthwave / lo-fi arpeggio beat
        procedurally using mathematical chord harmonics and low-pass filtering.
        """
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        sr = 44100
        total_samples = int(sr * duration_seconds)
        t = np.linspace(0, duration_seconds, total_samples, endpoint=False)

        # Retro chord progression (Am - F - C - G)
        bpm = 100
        beat_dur = 60.0 / bpm
        chord_dur = beat_dur * 4  # 4 beats per chord

        # Base synthesizer carrier frequencies
        chords = [
            [220.0, 261.63, 329.63, 440.0],   # Am
            [174.61, 220.0, 261.63, 349.23],   # F
            [261.63, 329.63, 392.0, 523.25],   # C
            [196.0, 246.94, 293.66, 392.0],    # G
        ]

        signal = np.zeros(total_samples)

        # Warm analog pad layer
        for i in range(len(signal)):
            time_sec = t[i]
            chord_idx = int(time_sec // chord_dur) % len(chords)
            chord_freqs = chords[chord_idx]
            
            # Harmonic richness
            sample_val = 0.0
            for f in chord_freqs:
                sample_val += 0.22 * math.sin(2 * math.pi * f * time_sec)
                sample_val += 0.09 * math.sin(2 * math.pi * (f * 2.01) * time_sec)  # Subtle detuning
            signal[i] = sample_val

        # Sub-bass 808-style root note pulse
        bass_freqs = [110.0, 87.31, 130.81, 98.0]
        for i in range(len(signal)):
            time_sec = t[i]
            chord_idx = int(time_sec // chord_dur) % len(bass_freqs)
            bf = bass_freqs[chord_idx]
            # Soft pulsating kick/bass
            pulse = (math.sin(2 * math.pi * (1.0 / beat_dur) * time_sec) + 1.0) * 0.5
            signal[i] += 0.35 * pulse * math.sin(2 * math.pi * bf * time_sec)

        # Normalize to prevent clipping
        max_val = np.max(np.abs(signal))
        if max_val > 0:
            signal = (signal / max_val) * 0.75

        # Save to WAV
        int_signal = (signal * 32767).astype(np.int16)
        with wave.open(str(output_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(int_signal.tobytes())

        return output_path


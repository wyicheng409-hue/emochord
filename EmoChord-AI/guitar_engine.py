"""MIDI generation and optional FluidSynth WAV rendering."""
import shutil
import subprocess

import pretty_midi

from chord_database import CHORD_SHAPES

OPEN_STRINGS = [40, 45, 50, 55, 59, 64]  # E A D G B e

GUITAR_TONES = {
    "鋼弦木吉他": 25,
    "尼龍弦吉他": 24,
    "電吉他（Jazz）": 26,
    "電吉他（Clean）": 27,
    "電吉他（Muted）": 28,
    "電吉他（Overdrive）": 29,
}


def chord_to_notes(chord_name):
    if chord_name not in CHORD_SHAPES:
        raise ValueError(f"資料庫沒有這個和弦：{chord_name}")
    shape = CHORD_SHAPES[chord_name]
    pitches = []
    for string_index, fret in enumerate(shape):
        if fret.lower() != "x":
            pitches.append(OPEN_STRINGS[string_index] + int(fret))
    return pitches


def generate_strumming_midi(chords, bpm=84, filename="EmoChord_Strumming.mid",
                            instrument_program=25):
    """Generate a four-chord acoustic-guitar strumming MIDI."""
    if not 50 <= int(bpm) <= 180:
        raise ValueError("BPM 必須介於 50 到 180。")
    midi = pretty_midi.PrettyMIDI(initial_tempo=int(bpm))
    guitar = pretty_midi.Instrument(program=int(instrument_program))
    beat = 60 / int(bpm)
    bar_duration = beat * 4
    eighth = beat / 2
    pattern = [(0, "D"), (2, "D"), (3, "U"), (4, "U"), (6, "D"), (7, "U")]

    for bar_index, chord_name in enumerate(chords):
        pitches = chord_to_notes(chord_name)
        bar_start = bar_index * bar_duration
        for step, direction in pattern:
            stroke_start = bar_start + step * eighth
            ordered_pitches = pitches if direction == "D" else pitches[::-1]
            for string_index, pitch in enumerate(ordered_pitches):
                start = stroke_start + string_index * 0.012
                note = pretty_midi.Note(
                    velocity=85 if direction == "D" else 72,
                    pitch=pitch,
                    start=start,
                    end=min(start + beat * 0.65, bar_start + bar_duration),
                )
                guitar.notes.append(note)
    midi.instruments.append(guitar)
    midi.write(filename)
    return filename


def render_guitar_tone(midi_path, wav_path, tone_name, soundfont_path=None):
    """Render a MIDI file to WAV using FluidSynth and a General MIDI SoundFont."""
    fluidsynth = shutil.which("fluidsynth")
    if not fluidsynth:
        raise RuntimeError("找不到 FluidSynth。Windows 請先安裝 FluidSynth。")
    if tone_name not in GUITAR_TONES:
        raise ValueError(f"不支援的音色：{tone_name}")

    if not soundfont_path:
        raise RuntimeError(
            "尚未指定 SoundFont 檔案。請下載合法的 General MIDI .sf2 音色庫，"
            "並在設定中提供其路徑。"
        )

    command = [
        fluidsynth, "-ni", "-F", wav_path, "-r", "44100",
        "-o", "synth.midi-bank-select=0",
        "-o", f"synth.midi-channel.0.program={GUITAR_TONES[tone_name]}",
        soundfont_path, midi_path,
    ]
    subprocess.run(command, check=True, capture_output=True, text=True)
    return wav_path

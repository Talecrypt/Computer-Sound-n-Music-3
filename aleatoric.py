import argparse
import random
import numpy as np
from scipy.io import wavfile
import scipy.signal

# Standard audio settings
SAMPLE_RATE = 48000

# Major scale semitone offsets
MAJOR_SCALE = [0, 2, 4, 5, 7, 9, 11]

CHORDS = {
    'I':   [0, 4, 7],
    'ii':  [2, 5, 9],
    'iii': [4, 7, 11],
    'IV':  [5, 9, 12],
    'V':   [7, 11, 14],
    'vi':  [9, 12, 16],
    'iv':  [5, 8, 12] 
}

# Available loop progressions
LOOPS = [
    ['I','IV','ii','V'], ['I','vi','ii','V'], ['I','iii','IV','iv'],
    ['I','V','ii','V'],  ['I','vi','IV','V'], ['IV','I','vi','IV'],
    ['I','V','vi','I'],  ['I','IV','iv','I'], ['IV','V','I','I'],
    ['vi','IV','I','V']
]

def get_frequency(base_freq, semitones):
    """Calculates the frequency of a note 'n' semitones away from the base frequency."""
    return base_freq * (2.0 ** (semitones / 12.0))

def generate_sawtooth(freq, duration, sample_rate=48000):
    """Generates a sawtooth wave with a slight envelope to prevent audio clicking."""
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    wave = scipy.signal.sawtooth(2 * np.pi * freq * t)
    
    # Apply a quick attack/decay envelope to smooth the start/end of the note
    envelope = np.ones_like(wave)
    fade_len = int(sample_rate * 0.01) 
    if len(wave) > fade_len * 2:
        envelope[:fade_len] = np.linspace(0, 1, fade_len)
        envelope[-fade_len:] = np.linspace(1, 0, fade_len)
        
    return wave * envelope

def main():
    parser = argparse.ArgumentParser(description="Aleatoric Music Generator")
    parser.add_argument('--output', type=str, help='Output WAV file (e.g., ALEATORIC.wav)')
    parser.add_argument('--bass', action='store_true', help='Bonus: Add a bass line')
    args = parser.parse_args()

    # 1. Select Song Structure
    structures = ["AABB/CC", "ABAB/CD", "AB/CDDD"]
    song_structure = random.choice(structures)
    print(f"Chosen Structure: {song_structure}")
    
    play_sequence = song_structure.replace('/', '') 

    # 2. Select Line Structures
    unique_letters = list(set(play_sequence))
    chosen_loops = random.sample(LOOPS, len(unique_letters))
    letter_to_loop = dict(zip(unique_letters, chosen_loops))

    # 3. Select Key (A3 to A4 inclusive) -> A3 is 220Hz
    # A3=0, A#3=1, B3=2 ... A4=12
    key_offset = random.randint(0, 12)
    base_freq = 220.0 * (2.0 ** (key_offset / 12.0))
    print(f"Key Offset from A3: +{key_offset} semitones")

    # 4. Select Tempo
    bpm = random.randint(80, 160)
    print(f"Tempo: {bpm} BPM")
    
    # Time math
    beat_duration = 60.0 / bpm
    eighth_duration = beat_duration / 2.0
    measure_duration = beat_duration * 4.0

    melody_track = []
    bass_track = []

    # 5. Generate Audio
    for letter in play_sequence:
        loop = letter_to_loop[letter]
        
        for chord in loop:
            chord_notes = CHORDS[chord]
            
            # --- Bonus: Bass Track ---
            if args.bass:
                # Bass plays the root note (chord_notes[0]), 2 octaves lower (-24 semitones)
                # as a whole note
                bass_freq = get_frequency(base_freq, chord_notes[0] - 24)
                bass_wave = generate_sawtooth(bass_freq, measure_duration, SAMPLE_RATE)
                bass_track.append(bass_wave)

            # --- Core: Melody Track ---
            for _ in range(8):
                if random.random() < 0.8:
                    note = random.choice(chord_notes)
                else:
                    note = random.choice(MAJOR_SCALE)
                
                # Force into the first octave
                note_octave_locked = note % 12
                
                freq = get_frequency(base_freq, note_octave_locked)
                wave = generate_sawtooth(freq, eighth_duration, SAMPLE_RATE)
                melody_track.append(wave)

    # Combine array chunks into continuous audio streams
    melody_audio = np.concatenate(melody_track)
    final_audio = melody_audio
    
    if args.bass:
        bass_audio = np.concatenate(bass_track)
        min_len = min(len(melody_audio), len(bass_audio))
        melody_audio = melody_audio[:min_len]
        bass_audio = bass_audio[:min_len]
        
        # Mix the tracks
        final_audio = melody_audio + (bass_audio * 0.6)

    # Normalize audio to prevent clipping and convert to 16-bit PCM
    max_amp = np.max(np.abs(final_audio))
    if max_amp > 0:
        final_audio = final_audio / max_amp
    
    # Scale to 16-bit integer range
    final_audio_16bit = np.int16(final_audio * 32767)

    if args.output:
        wavfile.write(args.output, SAMPLE_RATE, final_audio_16bit)
        print(f"Successfully saved to {args.output}")
    else:
        try:
            import sounddevice as sd
            import time
            
            print("Playing audio directly... (Press Ctrl+C to stop)")
            sd.play(final_audio_16bit, SAMPLE_RATE)
            
            # Calculate total duration of the song in seconds
            duration = len(final_audio_16bit) / SAMPLE_RATE
            start_time = time.time()
            
            while time.time() - start_time < duration:
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            sd.stop()
            print("\nPlayback forcibly stopped.")
        except ImportError:
            print("Error: 'sounddevice' module not found. Run with --output ALEATORIC.wav to save the file.")

if __name__ == '__main__':
    main()
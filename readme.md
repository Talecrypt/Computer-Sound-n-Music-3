# Aleatoric Music Generator
**Author:** Saif Abu Hananah

## Overview
This Python script generates aleatoric music. It randomly selects a song structure, maps Roman numeral chord loops to that structure, chooses a random tempo and key, and creates a melody using sawtooth waves. 

## How It Went
Generating the math for the frequencies was straightforward once I set A3 as the base. Handling the timing (BPM to seconds) and ensuring the arrays concatenated correctly took some care.

## Features Implemented
* **Core Requirements:** Fully implemented (Song structure mapping, chord generation, random tempo/key, 8th-note melody generation).
* **Audio Handling:** Uses `scipy.signal.sawtooth` for tone generation, wrapped in a quick 10ms envelope to avoid clicking. 
* **Bonus Feature - Bass (`--bass`):** I implemented the bass bonus. It calculates the root note of the active chord, drops it down two octaves (-24 semitones), and generates a whole-note waveform that is mathematically added to the melody NumPy array before rendering.

## Build & Run Instructions
Ensure you have `numpy`, `scipy`, and `sounddevice` installed via pip.

**To output to a file:**
`python aleatoric.py --output ALEATORIC.wav`

**To listen immediately via speakers:**
`python aleatoric.py`

**To run with the Bass bonus:**
`python aleatoric.py --bass`
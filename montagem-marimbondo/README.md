# MONTAGEM MARIMBONDO

Brazilian funk montagem / phonk. 130 BPM, A (phrygian/blues), 90 s. "Marimbondo" = hornet, which is the lead sound.

Everything is synthesized in Python from oscillators and noise, including the voice (a formant synthesizer
shouting "toma" and "ê"). No samples, loops, presets or reference audio were used.

| File | Speed | BPM | Root | Length |
|---|---|---|---|---|
| `wav/MONTAGEM MARIMBONDO.wav` | 1.00 | 130 | 55 Hz | 1:30 |
| `wav/MONTAGEM MARIMBONDO (slowed).wav` | 0.84 (-3 st) | 109 | 46 Hz | 1:47 |
| `wav/MONTAGEM MARIMBONDO (super slowed).wav` | 0.71 (-6 st) | 92 | 39 Hz | 2:07 |

## Hook

`A A Eb D C A` on 16ths 0 3 6 8 10 12, which is the beatboxed funk rhythm *tchu tcha tcha tchu tchu tcha*.
Every second bar ends on an E that dives an octave.

## Arrangement

| Bars | Time | |
|---|---|---|
| 0-3 | 0:00 | hook behind a filter, roll, "toma", 0.35 s silence |
| 4-11 | 0:07 | drop 1 |
| 12-19 | 0:22 | lead and sung voice trade bars, busier 808 |
| 20-25 | 0:37 | half-speed hook on a pluck, build, silence |
| 26-33 | 0:48 | drop 2: four-on-the-floor beat, rewritten hook |
| 34-37 | 1:03 | half-time, lead an octave down |
| 38-45 | 1:10 | final: agogô in 3-against-4, then the 808 plays the hook in unison |
| 46-47 | 1:25 | tape stop |

## Rebuild

```
pip install -r requirements.txt            # ffmpeg is only needed for ideas.py
python ideas.py                            # the three 8-bar sketches
python render.py /tmp/marimbondo           # full track + stems
python analyze.py /tmp/marimbondo          # report + spectrogram PNG
python slowed.py /tmp/marimbondo wav       # slowed versions
```

`song.py` holds the notes and arrangement, `synths.py` the instruments, `mix.py` the mix settings and master.
`drafts/` keeps the three earlier drafts with their reports; `report.txt` is the final one.

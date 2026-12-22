"""Render the six original example WAVs with the Python standard library."""
from array import array
from math import sin, tanh, tau, exp
from pathlib import Path
from random import Random
import sys
import wave

RATE = 24000
# Bass root, close chord voicing, and the melody in MIDI notes.
BARS = [
    (38, [53, 57, 60, 64], [74, 77, 81, 76]),
    (34, [53, 57, 62, 65], [77, 76, 74, 69]),
    (41, [53, 57, 60, 64], [72, 77, 81, 84]),
    (36, [55, 60, 62, 64], [79, 76, 72, 76]),
]


class Score:
    def __init__(self, seconds=8, looping=False):
        self.data = [0.] * round(RATE * seconds)
        self.looping = looping
        self.rng = Random(290)

    def add(self, at, index, value):
        i = at + index
        if self.looping or i < len(self.data):
            self.data[i % len(self.data)] += value

    def tone(self, start, pitch, seconds, gain, voice='key'):
        at = round(RATE * start)
        w = tau * 440 * 2 ** ((pitch - 69) / 12)
        attack = dict(key=.004, pad=.116, bass=.012, pulse=.002)[voice]
        for i in range(round(RATE * seconds)):
            t = i / RATE
            phase = t * w
            env = min(1, t / attack, (seconds - t) / (.25 * seconds))
            if voice == 'key':
                signal = (sin(phase) + .31 * sin(2.002 * phase) * exp(-6*t)
                          + .22 * sin(3.98 * phase) * exp(-16*t))
                env *= exp(-3.2 * t)
            elif voice == 'pad':
                signal = .55*sin(phase) + .45*sin(phase*1.004) + .16*sin(2*phase)
                env *= .78 + .22*sin(tau*.5*t)
            elif voice == 'bass':
                signal = sin(phase) + .46*sin(phase*2) + .16*sin(phase*3)
                env *= .56 + .44*exp(-12*t)
            else:
                signal = sin(phase + .55*sin(2*phase)*exp(-14*t))
                env *= exp(-10*t)
            self.add(at, i, gain*signal*env)

    def drum(self, start, kind, gain):
        at = round(RATE * start)
        old = 0.
        for i in range(int(.38 * RATE)):
            t = i / RATE
            x = self.rng.uniform(-1, 1)
            if kind == 'kick':
                v = sin(tau*(48*t + 3.2*(1-exp(-42*t))))*exp(-12*t)
            elif kind == 'snare':
                v = .55*sin(tau*186*t)*exp(-30*t) + .62*x*exp(-21*t)
            else:
                v = .54*(x-old)*exp(-57*t)
            old = x
            self.add(at, i, v*gain*min(1, t*1100, (.38-t)*55))

    def dash(self):
        low = 0.
        for i in range(len(self.data)):
            t = i / RATE
            low += (.05 + t*.85)*(self.rng.uniform(-1, 1) - low)
            env = (1 - exp(-23*t))*exp(-9*t)*min(1, (.48-t)*17)
            self.data[i] = env*(low + .15*sin(tau*(820*t-720*t*t)))

    def write(self, path):
        data = self.data
        peak = max(map(abs, data))
        samples = array('h', (round(25500*tanh(1.72*x/peak)) for x in data))
        if sys.byteorder != "little":
            samples.byteswap()
        with wave.open(str(path), 'wb') as out:
            out.setparams((1, 2, RATE, 0, 'NONE', ''))
            out.writeframes(samples.tobytes())


def arrange(level):
    song = Score(looping=True)
    for bar, (root, tones, tune) in enumerate(BARS):
        b = bar * 2
        for i, pitch in enumerate(tones):
            song.tone(b + .018*i, pitch, 2.37, .10, 'pad')
        for k, (pos, pitch) in enumerate(zip([0, .375, .75, 1.5], tune)):
            at = b + pos
            song.tone(at, pitch, 1.22, [.39, .29, .36, .22][k])
            song.tone(at + .375, pitch, .78, .074)
            if level == 2:
                song.tone(at, pitch-12, .53, .16, 'pulse')
        if level == 0:
            song.tone(b, root, 2.08, .23, 'bass')
            song.tone(b + 1.25, tones[2]+12, .7, .105)
            continue
        for j in range(4 if level == 1 else 8):
            offset = j * (.5 if level == 1 else .25)
            song.tone(b + offset, root + (12 if j % 4 == 3 else 0),
                      .42 if level == 1 else .22, .27, 'bass')
        for j in range(8):
            song.drum(b+.25*j, 'hat', .105 if j%2 else .05)
            if level == 2:
                song.tone(b+.25*j+.125, tones[[0,2,1,3][j%4]]+12, .24, .125, 'pulse')
        for pos in ([0, .75, 1] if level == 1 else [0, .375, .75, 1, 1.75]):
            song.drum(b+pos, 'kick', .43)
        for pos in [.5, 1.5]:
            song.drum(b+pos, 'snare', .24)
        if level == 2 and bar in (1, 3):
            for j in range(1, 4):
                song.drum(b+1.5+j*.125, 'snare', .07 + j*.032)
    return song


def render(target):
    target.mkdir(parents=True, exist_ok=True)
    if any(target.glob('*.wav')):
        raise SystemExit('Use a folder without existing WAV files.')
    for level, name in enumerate(('explore', 'battle', 'boss')):
        arrange(level).write(target / (name + '.wav'))
    win = Score(1.5)
    for i, pitch in enumerate((62, 69, 74, 77, 81, 86)):
        win.tone(.12*i, pitch, .88, .33)
    for pitch in (50, 57, 65):
        win.tone(.58, pitch, .91, .16, 'pad')
    win.write(target / 'victory.wav')
    coin = Score(.4)
    coin.tone(0, 81, .18, .27, 'pulse')
    coin.tone(.09, 86, .31, .30)
    coin.write(target / 'pickup.wav')
    rush = Score(.48)
    rush.dash()
    rush.write(target / 'dash.wav')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python tools/sounds.py OUTPUT_FOLDER')
    render(Path(sys.argv[1]))

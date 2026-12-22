"""Run from any directory with Python 3.9+. Checks shipped assets and wiring."""
from array import array
from pathlib import Path
import sys
import wave

root = Path(__file__).resolve().parents[1]
files = dict(explore=8, battle=8, boss=8, victory=1.5, pickup=.4, dash=.48)
gd = (root / 'Godot/main.gd').read_text(encoding='utf-8')
web = (root / 'Web/index.html').read_text(encoding='utf-8')
js = (root / 'Web/music.js').read_text(encoding='utf-8')
assert 'res://Godot/main.tscn' in (root / 'project.godot').read_text()
assert 'res://Godot/main.gd' in (root / 'Godot/main.tscn').read_text()
assert set(f.stem for f in (root / 'audio').glob('*.wav')) == set(files)
seen = set()
for name, seconds in files.items():
    assert f'res://audio/{name}.wav' in gd
    kind = 'fx' if name in ('pickup', 'dash') else 'scene'
    assert f'data-{kind}="{name}"' in web and f"'{name}'" in js
    with wave.open(str(root / 'audio' / (name + '.wav')), 'rb') as f:
        assert f.getparams()[:4] == (1, 2, 24000, round(24000 * seconds))
        raw = f.readframes(f.getnframes())
        assert len(raw) == f.getnframes()*2 and raw not in seen
        seen.add(raw)
        data = array("h", raw)
        if sys.byteorder != "little":
            data.byteswap()
        peak = max(map(abs, data))/32768
        edge = abs(data[0] - data[-1])/32768
        assert .3 < peak < .95
        assert edge < .035, (name, edge)
        assert all(any(data[i:i+2400]) for i in range(0, len(data), 2400))
        print(f'{name:8} {seconds:4.2f}s  peak {peak:.3f}  boundary step {edge:.5f}')
print('PASS  Six WAVs and expected file references. Run the playback checks separately.')

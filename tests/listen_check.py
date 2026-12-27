"""Check the listening loop with synthetic renders. REAPER is not started."""
import array
import contextlib
import csv
import io
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

import listen


def tone(path, spans, length, rate=48000, width=3):
    data = array.array('d', bytes(8*round(length*rate)))
    for start, hz, gain in spans:
        for i in range(round(2*rate)):
            j = round(start*rate)+i
            if j < len(data):
                data[j] = gain*math.sin(math.tau*hz*i/rate)
    pcm = b''.join(int(v*(2**(8*width-1)-1)).to_bytes(width, 'little', signed=True)*2 for v in data)
    with wave.open(str(path), 'wb') as out:
        out.setparams((2, width, rate, 0, 'NONE', ''))
        out.writeframes(pcm)


def refuses(call, text):
    try:
        call()
    except SystemExit as error:
        assert text in str(error), error
    else:
        raise AssertionError(text)


# BS.1770: a 997 Hz sine at 0 dBFS in one channel reads -3.01.
for rate in 44100, 48000, 96000:
    sine = array.array('d', (math.sin(math.tau*997*i/rate) for i in range(rate)))
    assert abs(listen.loudness((rate, sine, array.array('d', bytes(8*rate))))+3.01) < .03

with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder)
    refs = folder/'Refs'
    refs.mkdir()
    # Big-endian 16-bit AIFF with a second of silence before the note.
    pcm = b''.join(struct.pack('>hh', *(2*[int(9000*math.sin(math.tau*130.8*i/44100)) if i >= 0 else 0]))
                   for i in range(-44100, 3*44100))
    comm = struct.pack('>hIh', 2, len(pcm)//4, 16)+bytes.fromhex('400eac44000000000000')
    body = b'AIFFCOMM'+struct.pack('>I', len(comm))+comm+b'SSND'+struct.pack('>I', len(pcm)+8)+bytes(8)+pcm
    (refs/'c3.aiff').write_bytes(b'FORM'+struct.pack('>I', len(body))+body)
    (refs/'index.csv').write_text('MIDI,Note,Dynamic,File\n48,C3,mf,c3.aiff\n')
    sound = listen.audio(refs/'c3.aiff')
    assert sound[0] == 44100 and abs(listen.onset(sound)-.99) < .006

    script = [sys.executable, '-B', listen.__file__]
    made = subprocess.run([*script, 'make', 'bonbon-piano', '--label', 'less hammer', '--old-settings', '88 35',
                           '--settings', '40 35', '--notes', '48,60', '--reference', str(refs), '--folder', str(folder/'S')],
                          text=True, capture_output=True, env={'PATH': '/usr/bin:/bin'})
    assert made.returncode == 0 and 'REAPER not found' in made.stdout, made
    session, = (folder/'S').iterdir()
    for name, values in ('Old', '88 35'), ('New', '40 35'):
        text = (session/name/'Render.RPP').read_text()
        assert f'<JS "<Project>/bonbon-piano.jsfx" ""\n        {values}\n' in text
        assert (session/name/'Effects/bonbon-piano.jsfx').is_file()
        ticks = [int(line.split()[1]) for line in text.splitlines() if line.startswith('        E ')]
        assert sum(ticks) == 2*3.5*960
    same = subprocess.run([*script, 'make', 'bonbon-piano', '--label', 'x', '--folder', str(folder/'T')],
                          text=True, capture_output=True)
    if not subprocess.run(['git', 'status', '--porcelain', 'Effects'], cwd=listen.ROOT, capture_output=True).stdout:
        assert same.returncode and 'No difference' in same.stderr
    refuses(lambda: listen.mix(session), 'in REAPER first')
    tone(session/'Old/Render.wav', [(.125, 130.8, .1), (3.625, 261.6, .1)], 8)
    shutil.copy(session/'Old/Render.wav', session/'New/Render.wav')
    refuses(lambda: listen.mix(session), 'identical')
    tone(session/'New/Render.wav', [(.125, 130.8, .4)], 8)
    with contextlib.redirect_stdout(io.StringIO()) as shown:
        refuses(lambda: listen.mix(session), 'New C4 v90 is silent')
        tone(session/'New/Render.wav', [(.125, 130.8, .4), (3.625, 261.6, .4)], 8)
        listen.mix(session)
    assert 'No reference for C4' in shown.getvalue()
    refuses(lambda: listen.mix(session), 'already mixed')

    # Equal level, no hint of the variant in anything the listener opens.
    clips = sorted((session/'Clips').iterdir())
    assert len(clips) == 5 and len({path.stat().st_size for path in clips if 'Ref' not in path.name}) == 1
    levels = [listen.loudness(listen.audio(path)) for path in clips]
    assert max(levels)-min(levels) < .1 and abs(levels[0]+24) < .1
    blind = (session/'Blind.RPP').read_text()
    assert blind.count('<ITEM') == 5 and blind.count('FILE "Clips/') == 5
    for text in blind, (session/'Scores.csv').read_text():
        assert not any(word in text for word in ('Old', 'New', 'hammer'))

    key = json.loads((session/'key.json').read_text())
    rows = list(csv.DictReader((session/'Scores.csv').open()))
    assert len(rows) == 4
    diary = folder/'Listening.csv'
    refuses(lambda: listen.log(session, diary), 'No scores yet')

    def score(count, best=70):
        with (session/'Scores.csv').open('w', newline='') as out:
            writer = csv.DictWriter(out, listen.SCORES)
            writer.writeheader()
            for i, row in enumerate(rows):
                name = key['answers'][row['Trial']]['samples'][row['Sample']]
                writer.writerow(row | {'Score': (best if name == 'New' else 55) if i < count else ''})

    score(1)
    refuses(lambda: listen.log(session, diary), 'every sample in a trial')
    score(2, 101)
    refuses(lambda: listen.log(session, diary), 'Check trial')
    assert not diary.exists()
    score(4)
    with contextlib.redirect_stdout(io.StringIO()) as shown:
        listen.log(session, diary)
    assert 'Mean +15.0. Better 2, worse 0' in shown.getvalue()
    refuses(lambda: listen.log(session, diary), 'Already logged')
    saved = list(csv.DictReader(diary.open()))
    assert len(saved) == 4 and {(r['Variant'], r['Score'], r['Settings']) for r in saved} == {
        ('New', '70', '40 35'), ('Old', '55', '88 35')}
    assert all(r['Label'] == ('less hammer' if r['Variant'] == 'New' else 'HEAD') for r in saved)
print('Listening loop: AIFF, onset, loudness, blind clips, scoring and refusals OK')

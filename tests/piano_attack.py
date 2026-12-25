"""Generate an isolated REAPER listening test using project-local JSFX."""
from pathlib import Path
import hashlib
import re
import sys
from native_source import fx, probe_source
from probe_project import LocalProject

src = (fx/'pudding-piano.jsfx').read_text()
trial = LocalProject('PianoAttack')

def treble_unison(code):
    """AB and AC auditions. Read the three existing fundamentals before summing."""
    def change(before, after):
        nonlocal code
        assert code.count(before) == 1
        code = code.replace(before, after)

    # Let the outer strings drift apart. Keep the centre at concert pitch.
    change('240/hz);', '240/hz)+min(3.2,5.7*treble^2);')
    # Retain more bridge motion once the top notes lose their prompt attack.
    change('p[24]=(0.55', '''p[23]+=0.34*min(1,max(0,(p[1]-93)/5));
    p[24]=(0.55''')
    change('upper_sum=shock=', 'side=upper_sum=shock=')
    change('    upper_sum+=voice*upper_feed[p/stride];', """
    // Project the same motion into a centred core and a lateral difference.
    // Both start at zero when the strings move together.
    bite=attack_gain[p/stride];
    transfer=p[10]+ring[p/stride]*transfer*transfer*transfer
             +p[27]*(p[29]+rise[p/stride]*upper_feed[p/stride]);
    transfer*=bite*p[17]*level;
    voice+=0.38*transfer*(2*modes[7]-modes[3]-modes[11]);
    side+=0.39*transfer*(modes[3]-modes[11]);
    upper_sum+=voice*upper_feed[p/stride];""")
    change('piano_gain=pf_crown(piano_gain,abs(piano_out),ceiling,recovery);',
           """side*=0.59386*layer_gain;
piano_gain=pf_crown(piano_gain,abs(piano_out)+abs(side),ceiling,recovery);""")
    change('spl0=spl1=piano_out*piano_gain;', """spl0=(piano_out+side)*piano_gain;
spl1=(piano_out-side)*piano_gain;""")
    return code


def sustained_unison(code):
    """AC: taper the extra sustain away before AB's high treble."""
    code = code.replace('knock=pf_reserve(voices);', """knock=pf_reserve(voices);
hold=pf_reserve(2*voices);
hold_rate=pf_slew(0.32);""")
    code = code.replace('  k=0; n=1; p[18]=0;', """  // Keep one stable pitch as the outside strings move out of phase.
  tail=max(0,1-((p[1]-85)/8)^2)^2;
  hit ? (
    hold[p/stride]=0;
    hold[voices+p/stride]=3.1*tail;
    p[22]*=1-0.8*tail;
  );
  k=0; n=1; p[18]=0;""")
    code = code.replace('life/(loss*(1+0.12*j))',
                        'life*(n==1 && j==1 ? 1+tail : 1)/(loss*(1+0.12*j))')
    return code.replace('    upper_sum+=voice*upper_feed[p/stride];', """    hold[p/stride]+=hold_rate*(hold[voices+p/stride]-hold[p/stride]);
    voice+=modes[7]*hold[p/stride]*p[17]*level;
    upper_sum+=voice*upper_feed[p/stride];""")


def hammer_frame(code):
    """AD: let a short frame response carry more of the contact sound."""
    for before, after in (
        ('frame,96,0.092,0.80', 'frame,96,0.092,0.18'),
        ('frame+5,172,0.070,0.56', 'frame+5,172,0.070,0.14'),
        ('frame+10,307,0.041,0.38', 'frame+10,465,0.050,0.70'),
        ('knock_gain=0.30*', 'knock_gain=0.075*'),
    ):
        assert code.count(before) == 1
        code = code.replace(before, after)
    return code


def stereo_board(code):
    """AE: read both components of three existing board modes after their tick."""
    before = 'side*=0.59386*layer_gain;'
    assert code.count(before) == 1
    return code.replace('board_dc=0;', 'board_dc=side_low=0;\nside_rate=pf_lowpass(550);').replace(before, """// 920, 1230 and 1680 Hz. Only the stereo output sees this pickup.
lateral=0.80*board[28]+0.62*board[27]
       +0.8*board[68]+0.8*board[67]
       +0.45*board[33]+0.70*board[32];
side_low+=side_rate*(lateral-side_low);
side=(0.25*side+lateral-side_low)*0.59386*layer_gain;""")


def shimmer_board(code, partials=6, width=1.58):
    """Spread the board and send more string partials to its upper modes."""
    send = 'upper_sum+=voice*upper_feed[p/stride];'
    pickup = '0.25*side+lateral-side_low'
    assert code.count(send) == code.count(pickup) == 1
    return code.replace(send, f"""// Above MIDI 76 the first three modes are the unison fundamentals.
    transfer=(tone-modes[3]-modes[7]-modes[11])*p[17]*level;
    voice+={partials}*transfer*upper_feed[p/stride];
    upper_sum+=voice*upper_feed[p/stride];""").replace(
        pickup, f'0.25*side+{width}*(lateral-side_low)')


def closer_unison(code):
    """Limit the beat rate without changing concert pitch or lower keys."""
    spread = 'spread=min(0.45+2.65*(1-bass)^4,240/hz)+min(3.2,5.7*treble^2);'
    assert code.count(spread) == 1
    return code.replace(spread, spread + '\n  spread=min(spread,2400/hz);')


def softer_partials(code):
    """Keep AJ through G6, then taper the extra partial send to AF by E7."""
    send = 'voice+=23*transfer*upper_feed[p/stride];'
    assert code.count(send) == 1
    return code.replace(send, 'voice+=(23-17*min(1,max(0,(p[1]-91)/9)))*transfer*upper_feed[p/stride];')


def rim_reflections(code, gain):
    """Listen to AM through a short, fixed version of the existing Pavlova network."""
    # Unequal paths of 3.4 to 7.6 ms, before applying the decay coefficients.
    paths = (165, 185, 217, 238, 271, 300, 324, 366)
    taps = '\n'.join(f'rim.n{i}=floor({n}*srate/48000+0.5);' for i, n in enumerate(paths))
    init = f"""rim.pf_room_init(pf_reserve(10*ceil(0.16*srate)));
{taps}
rim.pf_room_set(0,0.21,5700,100);
"""
    # Return only to the listener. Leave the bridge, strings and direct attack alone.
    signal = f"""rim.pf_room_tick(piano_out,piano_out);
piano_out+={gain}*0.5*(rim.out_l+rim.out_r);
side+={gain}*0.5*(rim.out_l-rim.out_r);
"""
    limiter = 'piano_gain=pf_crown('
    assert code.count(limiter) == code.count('@block') == 1
    return code.replace('import modes.jsfx-inc', 'import modes.jsfx-inc\nimport reverb.jsfx-inc').replace(
        '@block', init+'@block').replace(limiter, signal+limiter)


def open_strings(code, duplex=False):
    """Add passive treble strings after AO's bridge, outside the voice pool."""
    # One mode per open key. AQ adds two short sections at approximate
    # harmonic ratios, not measured lengths from the reference piano.
    init = """open_count=109-first_open;
open_bank=pf_reserve(open_count*5);
own=pf_reserve(open_count);
memset(own,0,open_count);
"""
    if duplex:
        init += "ends=pf_reserve(open_count*10);\n"
    init += """i=0;
loop(open_count,
  f=srate*pf_note_step(first_open+i,base_hz);
  pf_body_mode(open_bank+5*i,f,0.82-0.019*i,2.8);
"""
    if duplex:
        init += """  pf_body_mode(ends+10*i,f*2.003,0.31,1.9);
  pf_body_mode(ends+10*i+5,f*3.014,0.19,1.3);
"""
    init += """  i+=1;
);
"""
    # Exclude each struck key's own voice from its passive fundamental.
    # Use both displacement components for spatially distinct pickups.
    signal = """i=ring_mid=ring_side=0;
drive=sum+low_sum;
loop(open_count,
  q=open_bank+5*i;
  ring_mid+=pf_body_radiate(q,1,drive-own[i]);
  ring_side+=(0.72-0.08*i)*q[2];
  own[i]=0;
"""
    if duplex:
        signal += """  q=ends+10*i;
  ring_mid+=pf_body_radiate(q,2,drive);
  ring_side+=0.65*(q[2]-q[7]);
"""
    signal += """  i+=1;
);
piano_out+=0.59386*layer_gain*ring_mid;
side+=0.59386*layer_gain*ring_side;
"""
    source = 'voice=piano_voice(p,modes);'
    pickup = 'rim.pf_room_tick(piano_out,piano_out);'
    assert code.count(source) == code.count(pickup) == code.count('@block') == 1
    return code.replace('@block', init+'@block').replace(source, source+"""
    p[1]>=first_open && p[1]<=108 ? own[p[1]-first_open]+=voice;""").replace(pickup, signal+pickup)


def balance_treble(code):
    """AS: reduce the extra partial send and sustain the centre treble string."""
    send = '(23-17*min(1,max(0,(p[1]-91)/9)))'
    hold = 'hold[voices+p/stride]=3.1*tail;'
    assert code.count(send) == code.count(hold) == 1
    # Let the second partial bloom around C6/E6 without boosting the attack.
    return code.replace(send, '(2+8*max(0,1-((p[1]-86)/5)^2)*upper_feed[p/stride])').replace(hold, hold+"""
    hold[voices+p/stride]+=6*max(0,1-abs(p[1]-96)/6);""")


def piano_touch(code):
    """AT: keep AS at velocity 90 and change only this piano's response."""
    # The shared allocator stores sqrt(velocity/127). Compute gains at note-on.
    edits = [
        ('@block', 'touch=pf_reserve(2*voices);\n@block'),
        ('  hit=p[14]!=p[3];', """  hit=p[14]!=p[3];
  hit ? (
    delta=floor(127*p[4]^2+0.5)-90;
    accent=(max(0,delta)/37)^2;
    touch[p/stride]=pf_gain(0.09*delta+8.2*accent);
    // Keep the highest unisons clear. Fade in above the three-string break.
    band=min(1,max(0,min((p[1]-76)/5,(96-p[1])/8)));
    colour=delta>0 ? 18.5*accent : 0.16*delta*min(1,max(0,(86-p[1])/5));
    touch[voices+p/stride]=pf_gain(band*colour)-1;
  );"""),
        ('voice,transfer,bite)', 'voice,transfer,bite,delta,accent,band,colour)'),
        ('  voice=tone*p[17]*p[10]*level;', """  level*=touch[p/stride];
  colour=touch[voices+p/stride];
  colour ? (
    // Let bright partials rise with the existing upper pickup after impact.
    colour>0 ? colour*=(upper_feed[p/stride]/max(0.000001,attack_gain[p/stride]))^2;
    tone+=colour*(tone-modes[3]-modes[7]-modes[11]);
  );
  voice=tone*p[17]*p[10]*level;"""),
        ('shock+=impulse*', 'shock+=touch[p/stride]*impulse*'),
        ('shock+=0.32*', 'shock+=touch[p/stride]*0.32*'),
        ('travel+=0.6*', 'travel+=touch[p/stride]*0.6*'),
    ]
    for old, new in edits:
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    return code


def direct_action(code, close=False):
    """Hear the existing frame and action directly, outside bridge feedback."""
    output = 'piano_out=0.59386*(radiated+'
    pickup = 'side=(0.25*side+'
    assert code.count(output) == code.count(pickup) == 1
    # AH and AI share the close pickup. Keep AG for the earlier comparison.
    if close:
        mid = '165*(frame[3]+frame[8])+150*frame[13]+9*mechanism'
        side = '130*(frame[2]-frame[7])-135*frame[12]+5*felt_gain*(brush-felt_noise)'
    else:
        mid = '28*(frame[3]+frame[8])-16*frame[13]+1.5*mechanism'
        side = '45*(frame[2]-frame[7])-62*frame[12]+felt_gain*(brush-felt_noise)'
    return code.replace(output, f"""// The hammer and key stop share the 96, 172 and 465 Hz frame modes.
action_mid={mid};
action_side={side};
piano_out=0.59386*(radiated+action_mid+""").replace(
        pickup, 'side=(action_side+0.25*side+')


# Pass the 71b84df JSFX to audition the full range at the same hardness.
versions = []
compare_tail = sys.argv[1:] == ['--tail']
compare_strike = sys.argv[1:] == ['--strike']
compare_ring = sys.argv[1:2] == ['--ring']
board_trials = {
    '--hold': ('Hold', 'AB', 'AC'),
    '--knock': ('Knock', 'AC', 'AD'),
    '--width': ('Width', 'AD', 'AE'),
    '--shimmer': ('Shimmer', 'AE', 'AF'),
    '--action': ('Action', 'AF', 'AG'),
    '--contrast': ('Contrast', 'AF', 'AH', 'AI'),
    '--bloom': ('Bloom', 'AF', 'AJ'),
    '--unison': ('Unison', 'AJ', 'AK', 'AL', 'AM'),
    '--balance': ('Balance', 'AQ', 'AR', 'AS'),
    '--open': ('Open', 'AO', 'AP', 'AQ'),
    '--rim': ('Rim', 'AM', 'AN', 'AO'),
}
option = sys.argv[1] if len(sys.argv) > 1 else ''
focus = option == '--focus'
touch = focus or option in ('--touch', '--survey')
dynamics = touch or option == '--dynamics'
if dynamics:
    option = '--balance'
compare_hold = option in board_trials
reference = compare_hold or compare_ring or sys.argv[1:2] == ['--reference']
if reference and len(sys.argv) > 3:
    sys.exit('usage: piano_attack.py (--reference | --ring | --hold | --knock | --width | --shimmer | --action | --contrast | --bloom | --unison | --rim | --open | --balance | --dynamics | --touch | --survey | --focus) [DIRECTORY_WITH_IOWA_MF_AIFF]')
compare_board = reference or sys.argv[1:] == ['--board']
if not (compare_board or compare_tail or compare_strike) and len(sys.argv)>1:
    versions.append(('T Strings', Path(sys.argv[1]).read_text()))
versions.append(('W Strings', src))
edges = [(48*i, 40, key, 90) for i, key in enumerate((31,32,33,34,43,44,45,46))]
phrase = [(0, 48, 45, 96), (60, 42, 57, 83), (108, 48, 60, 104),
          (168, 60, 69, 93), (240, 34, 76, 85),
          (288, 68, 45, 78), (288, 68, 60, 83), (288, 68, 64, 73),
          (288, 68, 71, 71)]


def midi(sequence, length):
    events = []
    for start, duration, key, velocity in sequence:
        events.extend([(start, 144, key, velocity), (start+duration, 128, key, 0)])
    events.append((96*length, 176, 123, 0))
    notes = ''
    last = 0
    for tick, status, key, velocity in sorted(events):
        notes += f'        E {tick-last} {status:02x} {key:02x} {velocity:02x}\n'
        last = tick
    return notes


rpp = '<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n'
cases = []
normal = [(t, length, key, 90) for t, length, key, _ in phrase]
wound = [(96*i, 88, key, 90) for i, key in enumerate((33,34,43,44))]
registers = [(48*i, 40, key, 90) for i, key in enumerate((21,36,48,60,72,84,96,108))]
treble = [(48*i, 36, key, 90) for i, key in enumerate((76,81,84,88,93,96,100,108))]
# A fresh instrument per held key keeps undamped treble notes isolated.
if compare_board:
    filename = 'Piano-Board.RPP'
    # Broaden the six upper board resonances without a per-key gain table.
    def broaden(match):
        hz, decay, weight = map(float, match.group(2, 3, 4))
        if hz < 920:
            return match[0]
        return f'{match[1]}{decay/2.2:.9f},{weight*0.52:.6f});'

    wider = re.sub(r'^(pf_body_mode\(board[^,]*,([0-9]+),)([0-9.]+),([0-9.]+)\);',
                   broaden, src, flags=re.M)
    assert sum(a != b for a, b in zip(src.splitlines(), wider.splitlines())) == 6
    versions = [('W', src), ('AA', wider)]
    keys = sections = ()
    if reference:
        # Iowa Steinway B mf. First onset frame at 44.1 kHz and first
        # 700 ms RMS (recording, W, AA). Never apply these trims to other takes.
        takes = [
            ('C6', 84, '897480810c72f06e', 13295, -42.78, -31.2, -30.7),
            ('E6', 88, '04994729611273ff', 8743, -38.99, -31.7, -29.1),
            ('A6', 93, 'e5b2cc6e9894e7fb', 8998, -45.06, -26.7, -29.7),
            ('C7', 96, 'dc6dbb6fde60ac33', 11193, -51.61, -29.7, -30.1),
            ('E7', 100, '7bade370ef37f110', 4463, -49.08, -35.5, -35.4),
        ]
        filename = 'Piano-Reference.RPP'
        ab_levels = {100: -34.92, 96: -30.81, 93: -30.99, 88: -29.40, 84: -30.85}
        if compare_ring:
            filename = 'Piano-Ring.RPP'
            versions = [('AA', wider), ('AB', treble_unison(wider))]
            takes = [(note, key, digest, frame, recorded, aa, ab_levels[key])
                     for note, key, digest, frame, recorded, w, aa in reversed(takes)]
        elif compare_hold:
            recordings = {take[1]: take[:5] for take in takes}
            ab = treble_unison(wider)
            ac = sustained_unison(ab)
            title, *labels = board_trials[option]
            use_rim = option in ('--rim', '--open', '--balance')
            filename = f'Piano-{title}.RPP'
            sounds = {'AB': ab, 'AC': ac}
            for label, parent, transform in [('AD', 'AC', hammer_frame), ('AE', 'AD', stereo_board),
                                             ('AF', 'AE', shimmer_board)]:
                if labels[-1] in sounds:
                    break
                sounds[label] = transform(sounds[parent])
            if 'AG' in labels:
                sounds['AG'] = direct_action(sounds['AF'])
            if 'AH' in labels:
                sounds['AH'] = direct_action(sounds['AF'], close=True)
            if use_rim or option in ('--contrast', '--bloom', '--unison'):
                # AJ isolates AI's board from its close action pickup.
                sounds['AJ'] = shimmer_board(sounds['AE'], partials=23, width=2.75)
            if 'AI' in labels:
                sounds['AI'] = direct_action(sounds['AJ'], close=True)
            if use_rim or option == '--unison':
                sounds['AK'] = closer_unison(sounds['AJ'])
                sounds['AL'] = softer_partials(sounds['AJ'])
                sounds['AM'] = softer_partials(sounds['AK'])
            if use_rim:
                sounds['AN'] = rim_reflections(sounds['AM'], 0.60)
                sounds['AO'] = rim_reflections(sounds['AM'], 1.15)
            if option in ('--open', '--balance'):
                sounds['AP'] = open_strings(sounds['AO'])
                sounds['AQ'] = open_strings(sounds['AO'], duplex=True)
                if option == '--balance':
                    # Scale both pickups before the rim, leaving AO's direct sound alone.
                    sounds['AR'] = sounds['AQ'].replace('0.59386*layer_gain*ring_', '0.05*0.59386*layer_gain*ring_')
                    sounds['AS'] = balance_treble(sounds['AR'])
            versions = [(label, sounds[label]) for label in labels]
            if option == '--unison':
                # Recorded metadata comes from the original reference set.
                levels = {100: (-33.93, -33.31, -33.96, -33.30),
                          96: (-27.83, -26.75, -27.66, -26.75),
                          93: (-26.63, -26.11, -26.30, -26.11)}
                takes = [(*t[:5], *levels[t[1]]) for t in reversed(takes) if t[1] in levels]
            else:
                # Seven hundred ms RMS in order: recording, then each trial below.
                columns = ('AB', 'AC', 'AD', 'AE', 'AF', 'AG', 'AH', 'AI', 'AJ')
                takes = [
                    ('C6', 84, '897480810c72f06e', 13295, -42.78, -30.85, -28.68, -28.78, -28.07, -27.13, -27.11, -26.75, -24.59, -24.83),
                    ('E6', 88, '04994729611273ff', 8743, -38.99, -29.40, -28.10, -28.25, -27.61, -26.54, -26.51, -25.98, -23.74, -24.08),
                    ('D6', 86, 'ea88c70c5289721d', 11031, -41.47, -30.40, -28.52, -28.63, -27.35, -25.84, -25.82, -25.46, -22.59, -22.79),
                    ('A5', 81, 'e846a6c12058ec8b', 10052, -40.22, -31.77, -30.45, -30.53, -28.32, -26.26, -26.25, -26.07, -22.48, -22.57),
                    ('G6', 91, '4ba2516bd67b315b', 8861, -45.49, -30.49, -30.12, -30.41, -30.03, -28.86, -28.81, -27.70, -25.54, -26.19),
                ]
                if use_rim:
                    recordings.update({t[1]: t[:5] for t in takes})
                    # AM, AN, AO. Start at C7, then check E7 and AJ's lower range.
                    levels = {96: (-26.75, -26.07, -25.27),
                              100: (-33.30, -32.33, -30.75),
                              84: (-24.83, -25.45, -25.49),
                              88: (-24.08, -24.32, -23.77),
                              81: (-22.57, -22.48, -22.23)}
                    if option in ('--open', '--balance'):
                        # AO, AP, AQ. Same held keys and reference offsets as --rim.
                        levels = {96: (-25.27, -24.93, -25.32),
                                  100: (-30.75, -30.77, -31.27),
                                  84: (-25.49, -24.40, -24.70),
                                  88: (-23.77, -23.68, -24.23),
                                  81: (-22.23, -21.11, -21.27)}
                    if option == '--balance':
                        # AQ, AR, AS.
                        levels = {96: (-25.32, -25.14, -22.64),
                                  100: (-31.27, -30.92, -30.08),
                                  84: (-24.70, -25.50, -25.65),
                                  88: (-24.23, -23.84, -23.87),
                                  81: (-21.27, -22.22, -22.36)}
                    takes = [(*recordings[key], *db) for key, db in levels.items()]
                else:
                    takes = [(*take[:5], *(take[5+columns.index(label)] for label in labels)) for take in takes]
                if option == '--bloom':
                    takes.append((*recordings[100], -35.45, -33.93))
        rpp += '  SAMPLERATE 48000 1 0\n  ZOOM 34 0 0\n'
        directory = Path(sys.argv[2]) if len(sys.argv) == 3 else fx.parent/'Examples/Media/Steinway-B'
        if dynamics:
            filename = 'Piano-Dynamics.RPP'
            # Digest, onset at 44.1 kHz and 700 ms RMS for Iowa and AS at pp and ff.
            # The recording labels are not measured MIDI velocities.
            extra = {
                'C7': (('53a7246c3afcd5e2', 18392, -63.52, -30.63), ('b2c65f8508d53c9c', 18753, -32.57, -19.64)),
                'E7': (('80ecea690d327021', 3827, -60.70, -37.33), ('bd3f53c1c2fed6ee', 21224, -36.12, -26.84)),
                'C6': (('8bbf93badcb6ddc8', 5226, -56.84, -34.19), ('3c01f95dc0474531', 20936, -28.30, -21.98)),
                'E6': (('414da3d6e102a610', 7843, -53.53, -32.74), ('f1a0682001f76095', 22018, -23.11, -20.19)),
                'A5': (('e4aef0dea79abb66', 7475, -49.68, -30.87), ('7325ba24e7928a33', 17149, -28.30, -18.73)),
            }
            versions = [('AS', sounds['AS'])]
            if touch:
                filename = 'Piano-Touch-Tone.RPP'
                versions = [('AT', piano_touch(sounds['AS']))]
                if focus or sys.argv[1] == '--survey':
                    from piano_survey import prepare
                    print(prepare(trial, versions[0][1], focus))
                    sys.exit()
                # AT at -24 dB output, with headroom for fortissimo.
                touch_levels = {96: (-47.12, -20.24), 100: (-53.84, -27.32),
                                84: (-50.70, -22.36), 88: (-49.24, -20.80),
                                81: (-47.37, -19.24)}
        for note, key, digest, frame, recorded, *levels in takes:
            mf = (digest, frame, recorded)
            if dynamics:
                pp, ff = extra[note]
                soft, loud = touch_levels[key] if touch else (pp[3], ff[3])
                layers = [('pp', 40, pp[:3], [soft]), ('mf', 90, mf, [levels[-1] - (12 if touch else 0)]),
                          ('ff', 127, ff[:3], [loud])]
            else:
                layers = [('mf', 90, mf, levels)]
            for dynamic, velocity, (checksum, onset, rms), trims in layers:
                path = directory.resolve() / f'{dynamic}{note}.aiff'
                if not path.is_file():
                    sys.exit(f'Missing Steinway B reference: {path}')
                if not hashlib.sha256(path.read_bytes()).hexdigest().startswith(checksum):
                    sys.exit(f'Uncalibrated recording: {path}')
                # Keep the first 10 ms before the onset. Fade before the next key.
                cases.append((f'{note} Steinway {dynamic}', None, (path, onset), rms))
                assert len(versions) == len(trims)
                for (label, code), db in zip(versions, trims):
                    name = f'{note} {label}' + (f' {dynamic} v{velocity}' if dynamics else '')
                    cases.append((name, code, [(0, 168, key, velocity)], db))
    else:
        sections = [(label, [(48*i, 42, k, 90) for i, k in enumerate(notes)])
                    for label, notes in [('Range', (84, 88, 93, 96, 100)),
                                         ('Adjacent', (85, 86, 87, 88, 89, 90, 91, 92))]]
elif compare_strike:
    filename = 'Piano-WYZ.RPP'
    # Y narrows the treble excitation. Keep the fundamental weight unchanged.
    term = 'weight/=1+32*bright*(n-1)^2;'
    assert src.count(term) == 1
    narrow = src.replace(term, 'weight/=1+96*bright*(n-1)^2;')
    # Z also sends the same brief felt noise to the existing upper board.
    # Reuse the random draw and its envelope, with no extra pitched modes.
    noise = 'p[19]*knock_gain*(knock[p/stride]+4*bite)*pf_noise()*level'
    assert narrow.count('voice+='+noise+';') == 1
    sharp = narrow.replace('voice+='+noise+';', f"""transfer={noise};
    voice+=transfer;
    upper_sum+=1.5*bite*transfer;""")
    versions = [('W', src), ('Y', narrow), ('Z', sharp)]
    keys = (84, 88, 93, 96, 100)
    sections = []
elif compare_tail:
    filename = 'Piano-WX.RPP'
    # Extend only the fundamental/second-partial send in piano_prompt.
    # Use the existing smooth treble transition. No change at either end.
    term = '(1-0.46*bright+1.45*bloom)'
    assert src.count(term) == 1
    candidate = src.replace(term, term+'*(1+2*bright*(1-bright))')
    versions = [('W', src), ('X', candidate)]
    keys = (84, 81, 86, 88, 90, 93, 76, 94)
    sections = []
else:
    filename = 'Sustain.RPP'
    keys = (60, 69, 72, 45, 48, 57, 81, 84, 24, 33, 36, 93, 96, 100, 88, 108)
    neighbors = [(36*i, 32, 89+i, 90) for i in range(9)]
    sections = [('F6-C#7', neighbors), ('Treble', treble), ('V90', normal), ('Registers', registers),
                ('Breaks', edges), ('Wound', wound), ('Phrase', phrase)]
for key in keys:
    for label, code in versions:
        cases.append((f'{label} {key}', code, [(0, 168, key, 90)], None))
held = len(cases)
for section, sequence in sections:
    for label, code in versions:
        cases.append((label+' '+section, code, sequence, None))
position = 0
natural = rpp
section_length = 5 if compare_board else 4
for index, (label, code, sequence, db) in enumerate(cases):
    length = 2 if index < held else section_length
    gain = 1 if db is None else 10**((-34-db)/20)
    if code is None:
        path, frame = sequence
        chain = ''
        source = f'''      SOFFS {frame/44100-0.010}
      FADEOUT 1 0.12 0 1 0 0 0
      <SOURCE WAVE
        FILE "{path}"
      >'''
    else:
        notes = midi(sequence, length)
        name = f'PF-Sustain-{index}.jsfx'
        trial.effect(name, probe_source(code, 'desc:'+label))
        chain = f'''    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS "{name}" ""
        88 35 4.2 15 205 {-24 if touch else -12}
      >
      WAK 0 0
    >'''
        source = f'''      <SOURCE MIDI
        HASDATA 1 48 QN
{notes}      >'''
    track = f'''  MARKER {index+1} {position} "{label}" 0 0 1 B 0
  <TRACK
    NAME "{label}"
    TRACKHEIGHT 42 0 0 0 0 0
    VOLPAN {gain} 0 -1 -1 1
    MAINSEND 1 0
{chain}
    <ITEM
      POSITION {position}
      LENGTH {length}
      LOOP 0
      NAME "{label}"
{source}
    >
  >
'''
    rpp += track
    if dynamics:
        # Keep the original pp/mf/ff differences with one trim per key and source.
        ff_db = cases[6*(index//6)+4+index%2][3]
        natural += track.replace(f'VOLPAN {gain} ', f'VOLPAN {10**((-34-ff_db)/20)} ')
    position += length
path = trial.folder / filename
path.write_text(rpp+'>\n')
print(path)

if dynamics:
    path = trial.folder / ('Piano-Touch.RPP' if touch else 'Piano-Range.RPP')
    path.write_text(natural+'>\n')
    print(path)

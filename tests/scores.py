"""Petit Fours demo scores. Each bar is 16 sixteenths at 960 PPQ."""
from pathlib import Path
import re
import sys

# Each gesture is (start, duration, note or voicing, velocity).
# Late sixteenths and rolled attacks are deliberate, never randomized.
def part(bars, swing=0, roll=0, wheel=(), pedal=()):
    events=[]
    for bar,gestures in enumerate(bars):
        for beat,length,keys,velocity in gestures:
            start=bar*3840+round(240*beat)+(swing if beat%2==1 else 0)
            notes=(keys,) if isinstance(keys,int) else keys
            for i,n in enumerate(notes):
                attack=start+i*roll
                release=start+round(length*240)
                v=velocity-(4 if 0<i<len(notes)-1 else 0)
                assert attack<release and 0<v<128 and 0<n<128
                events.extend([(attack,144,n,v),(release,128,n,0)])
    for start,end,peak,release in wheel:
        first=1 if (round(start*240),176,1,0) in events else 0
        for i in range(first,33):
            events.append((round((start+(end-start)*i/32)*240),176,1,round(peak*i/32)))
        for i in range(1,33):
            events.append((round((end+(release-end)*i/32)*240),176,1,round(peak*(32-i)/32)))
    for down,up in pedal:
        assert 0<=down<up<16*len(bars)
        events.extend([(round(240*down),176,64,127),(round(240*up),176,64,0)])
    limit=len(bars)*3840
    events.append((limit,176,123,0))
    active=set()
    lines=[]
    last=0
    for t,status,n,v in sorted(events):
        assert 0<=t<=limit
        if status==144:
            assert n not in active,(t,n)
            active.add(n)
        elif status==128:
            active.remove(n)
        assert len(active)<=8
        lines.append(f'        E {t-last} {status:02x} {n:02x} {v:02x}\n')
        last=t
    assert not active
    return ''.join(lines)

def line(*bars,**kwargs):
    # Compact monophonic notation: start/pitch/duration/velocity.
    return part([[(s,d,int(n),int(v)) for s,n,d,v in
                  (map(float,token.split('/')) for token in bar.split())] for bar in bars],**kwargs)


wafer=line('0/48/6/93 7/55/1/64 10/62/4/75','0/63/3/84 5/58/6/72 13/55/2/56',
             '0/48/4/92 6/55/2/64 9/65/4/82 14/63/1/66','0/62/6/78 8/55/2/59 11/50/4/67',swing=26)

def beats(kicks, swing, style, stop=False):
    bars=[]
    for i,bar in enumerate(kicks):
        hits=[(pos,.4,36,112 if pos==0 else 96 if pos%2==0 else 83) for pos in bar]
        hits+=[(4,.45,38,104),(12,.45,38,110)]
        if style!='light':
            hits+=[(12.06,.4,39,74),(3 if i%2==0 else 10,.35,56,62)]
        for pos in range(0,16,2):
            opened=pos==14 and i%2==0 or pos==6 and i==1
            hits.append((pos,.35,46 if opened else 42,76 if pos%4 else 50))
        if i%2: hits.extend([(3,.3,42,43),(7,.3,38,39),(11,.3,42,58)])
        if i==3 and stop:
            hits=[hit for hit in hits if hit[0]<=12]
            hits.extend([(9,.3,50,72),(10,.3,43,90),(11,.3,38,65)])
        elif i==3: hits.extend([(13,.3,50,78),(14,.4,43,87),(15,.3,37,73)])
        if i==0 and style=='break': hits.append((0,.4,49,61))
        bars.append(hits)
    return part(bars,swing=swing)


flight=line('0/36/.4/115 0/42/.3/58 2/42/.3/91 3/37/.3/65 4/38/.4/108 4/42/.3/46 '
            '6/36/.4/99 6/46/.4/83 7/38/.3/39 8/42/.3/54 9/36/.4/91 10/56/.3/70 '
            '10/42/.3/84 12/38/.4/113 12.06/39/.4/82 13/50/.3/73 14/43/.4/93 15/42/.3/57',swing=29)

# Same pickup on wire and bronze, then contrary motion and a shared stop.
hook='0/69/1.6/107 3/76/.9/75 5/79/1.4/94 7/78/2.5/112 11/74/.85/79 14/71/1.35/98'
dulcet=[
    line(hook,'2/59/1/73 6/64/1.2/68 10/67/1.1/82 13/66/.6/69',
         '0/69/1.6/110 3/76/.8/87 5/79/1.1/99 7/83/2.4/116 10/81/.7/82 11/79/1.4/97 14/76/1.3/91',
         '0/74/2.4/96 4/71/1.2/88 6/69/2/98 9/66/.7/76 10/64/1.3/93 12/62/2/108',swing=27),
    line('2/62/1/81 6/66/1/77 10/69/1.2/84 13/67/.6/73',hook,
         '2/71/1/88 6/67/.9/75 9/64/1.6/85 13/71/1.1/77',
         '2/66/1/80 5/69/.9/77 7/71/1/97 10/76/.9/85 12/78/1.5/103',swing=27),
    line('0/38/3/115 6/45/1/99 9/50/2/109 12/40/2/81 15/42/.75/88',
         '0/43/3/116 6/50/1/90 9/55/1.8/112 12/47/1/92 14/42/1/86',
         '0/40/4/119 6/47/1/85 9/52/1.8/111 11/50/.75/86 14/47/1.1/82',
         '0/33/3/118 5/40/1/89 8/45/1.4/112 11/37/.7/89 12/38/2.3/119',swing=27),
    beats([[0,6,9,12],[0,6,9,14],[0,6,9,11],[0,5,8,12]],27,'break',stop=True)]

# A two-beat answer grows into a duet above the bowed bass.
call='0/76/2.7/106 3/79/.8/86 4/83/2.6/111 7/81/1.25/89 9/78/3.4/101'
serenade=[
    line(call,'12/74/1.4/81 14/76/1.5/91',
         '0/79/2.6/101 3/83/.7/85 4/86/4.4/115 10/83/1.6/88 12/81/3.7/100',
         '0/78/3.5/97 5/76/.75/80 6/74/2.3/103 9/71/1.5/81 12/74/2.5/99',swing=21),
    line('12/67/1.7/80 14/71/1.6/94',call,
         '2/67/3/92 6/71/2/101 9/74/2.5/85 12/72/3.1/98',
         '0/71/2.6/95 3/69/1.7/79 6/66/2.4/90 9/64/1.6/84 12/66/2.6/94',swing=21),
    line('0/50/5.5/112 6/57/1.6/76 9/54/3/99 13/52/2.2/86',
         '0/48/6.3/105 7/55/2/83 10/59/3.2/102 14/57/1.35/89',
         '0/47/5.8/108 6/54/2.5/85 9/55/2/94 12/45/3.2/110',
         '0/43/4.6/109 5/50/2.4/81 8/45/2.8/99 12/50/2.6/112',swing=21),
    beats([[0,6,9,13],[0,7,10,14],[0,6,9,12],[0,5,8,12]],21,'light',stop=True)]

# Offbeat brass, hammered chord answers and a pitched drum turnaround.
parade=[
    line('0/69/1.35/107 3/72/.8/90 5/76/2/113 8/74/.7/82 9/72/2.5/100 14/67/1/79',
         '0/69/1.2/106 3/72/.7/91 5/77/3/113 10/76/1.1/89 12/72/2/94',
         '8/71/.85/81 9/72/.85/95 10/74/1.4/103 13/79/2.3/117',
         '0/76/2.5/107 4/74/.9/78 6/72/1/92 8/71/1.3/88 12/69/2.4/112',swing=23),
    part([[(0,4,45,102),(2,1.6,[55,60,64],84),(6,1.6,52,87),(8,3,43,96),(11,1.5,[55,59,64],88),(14,1.5,47,81)],
          [(0,4,41,104),(2,1.6,[57,60,64],89),(6,1.4,48,91),(8,3,43,96),(11,1.6,[55,59,62],84),(14,1.1,50,87)],
          [(0,3,38,110),(0,1.7,65,95),(2,1.6,69,100),(4,1.5,72,103),(6,1.6,[52,64,76],96),(8,3,43,96),(11,2,[53,59,64],91),(14,1.35,50,84)],
          [(0,3.5,[40,55,59],100),(4,1.4,52,90),(6,1.5,[56,62,65],82),(9,1.4,44,90),(12,2.8,[45,55,60,64],105)]],swing=23,roll=17),
    line('0/45/2/108 4/57/1.5/92 7/52/.9/68 10/45/1.6/90 12/55/1.2/102 15/52/.7/78',
         '0/41/2/110 4/57/1.6/89 6/53/.9/73 9/43/1.6/92 12/55/1.2/104 14/50/1/72',
         '0/38/2/109 3/50/1/73 5/57/1/86 7/53/1/81 8/43/2/100 12/55/1.5/98',
         '0/40/2/105 4/52/1.4/95 7/59/.7/79 9/56/.7/91 10/52/.7/95 11/47/.7/105 12/45/2.6/120',swing=23),
    beats([[0,6,10],[0,6,9],[0,6,8,14],[0,6,12]],23,'light',stop=True)]

# Pudding Octet. Pass the pickup between the winds, then bring it back in harmony.
pickup='0/76/2.5/102 3/79/.8/84 5/81/1.4/98 7/83/3.3/112 11/79/.9/83 14/76/1.3/94'
answer='0/74/2.4/98 3/71/.75/78 5/69/1.4/92 7/67/3/104 11/64/1.6/85 14/66/1.2/92'
changes=[[53,57,60,64],[52,55,59,62],[50,54,57,60],[49,55,59,64],
         [53,57,60,64],[54,57,60,64],[53,57,59,62],[52,55,59,60]]
octet=[
    line(pickup,'','','12/71/1/72 14/74/1/86',
         '0/76/2/93 3/79/.7/80 5/81/1/99 7/84/3/108 11/83/1/91 14/79/1/96',
         '8/78/2/90 11/81/1/86 14/84/1.5/99',
         '0/83/2/104 3/81/.8/88 5/79/2/99 8/76/1.6/91 11/74/1.5/86 14/71/1/85',
         '0/72/3/101 5/76/1.3/89 8/79/2/101 12/81/2/111',swing=24),
    line('',answer,'','2/64/2/81 6/68/1.6/89 9/71/2/96',
         '0/72/2/92 3/76/.7/80 5/77/1/88 7/81/3/94 11/79/1/82 14/76/1/86',
         '0/74/2/102 3/72/.7/83 5/69/2/92 8/66/2/96 11/69/1/88 14/72/1.5/91',
         '0/74/3/89 5/71/2/83 8/68/2/91 11/65/1.3/88 14/64/1/82',
         '0/64/3/91 5/67/1.3/83 8/71/2/90 12/72/2/102',swing=24),
    line('','','0/69/2.4/99 3/72/.8/80 5/74/1.4/95 7/78/3/111 11/76/1.1/89 14/72/1.1/86',
         '0/71/2/103 4/68/2/83 8/64/2/96','7/69/2/81 14/72/1/85',
         '0/69/2/86 5/66/2/80 8/62/3/90','0/65/3/90 6/62/1.3/81 8/59/3/88',
         '0/60/3/93 5/64/1.3/89 8/67/2/94 12/69/2/105',swing=24),
    part([[(2,1.5,notes,81),(10,1.8,notes,75)] if i<3 else
          [(0,2,notes,86),(4,1,76,83),(6,1,74,80),(8,1,71,89),(10,1,68,80),(12,2,64,95)] if i==3 else
          [(2,1.4,notes,78),(7,1.6,notes,83),(13,1,notes,72)] if i<7 else
          [(0,2.5,notes,88),(5,1.4,notes,75),(8,2,notes,81),(12,2.6,notes,98)]
          for i,notes in enumerate(changes)],roll=12,swing=24),
    part([[(0,1.1,c[1]+12,86),(4,.9,c[2]+12,78),(6,1,c[3]+12,76),(9,1,c[1]+12,83),(12,1.6,c[2]+12,89)]
          if i!=3 else [(1,1,61,74),(3,1,64,82),(5,1,67,88),(7,1,71,91)]
          for i,c in enumerate(changes)],swing=24),
    line('10/84/1/70 13/81/1/86','9/79/1/74 12/76/1/87','10/81/1/86 13/78/1/82',
         '0/76/1/89 3/79/1/83 6/83/1/86 9/86/1/95 12/83/1/82 15/80/.7/74',
         '4/81/1/81 10/84/1/92 13/83/1/76','2/78/1/82 6/81/1/87 12/84/1/90',
         '2/83/1/88 6/79/1/79 10/76/1/91 13/74/1/79','0/72/1/89 5/76/1/84 8/79/1/94 12/84/2/106',swing=24),
    line('0/41/5/107 6/48/1.5/89 9/45/3/100 14/43/1.3/83',
         '0/40/5/104 6/47/1.5/85 9/43/3/99 14/40/1/78',
         '0/38/5/107 6/45/1.5/89 9/42/3/98 14/39/1/81',
         '0/37/4/102 6/44/2/89 9/40/2/97 12/40/1.2/89 14/40/1/86',
         '0/41/5/110 6/48/1.5/88 9/45/3/103 14/43/1/88',
         '0/42/4/103 6/45/1.5/87 9/50/3/95 14/48/1/88',
         '0/47/5/108 6/42/1.5/89 8/40/3.5/106 13/44/1.8/89',
         '0/45/3/105 5/40/1.2/91 8/43/2/95 12/45/2/110',swing=24),
    part([[(t,1.2,n,v) for t,n,v in [(0,36,115),(3,60,60),(4,55,103),(6,43,90),(9,36,104),(12,55,105),(15,60,64)]]
          for _ in range(3)]+[[(0,2,36,108),(4,1,55,96),(7,1,48,89),(10,1,55,92),(12,1,60,89),(13,1,55,93),(14,1,50,98),(15,1,43,103)]]+
         [[(0,2,36,114),(3,1,60,65),(4,1,55,99),(6,1,43,92),(9,1,36,105),(11,1,60,73),(12,1,55,104),(14,1,48,83)]
          for _ in range(3)]+[[(0,2,36,111),(4,1,55,98),(5,1,43,82),(8,1,36,108),(10,1,55,92),(11,1,48,97),(12,2,36,119)]])]

# A dry piano pickup returns under the pedal before the winds enter.
bells=[(0,1.6,[48,55,64],78),(3,1.1,71,70),(5,1.2,74,85),(8,1.5,67,57),(11,1.3,64,72),(14,.8,62,48)]
nocturne=[
    part([bells,bells,
          [(0,2,[45,52,60],65),(5,1.6,[59,64],56),(10,1.3,67,53),(14,1,64,48)],
          [(0,2,[41,48,57],64),(4,1,60,48),(7,2,[64,67],61),(12,1.5,69,56)],
          [(0,2,[38,45,53],69),(4,1.4,[60,64],54),(9,2,[57,62],65),(14,1,60,48)],
          [(0,2,[43,50,59],76),(5,1.5,[57,62],58),(8,2,[53,56,64],73),(13,1,62,46)],
          [(0,1.5,[45,52,60],76),(3,1,67,67),(5,1.3,71,81),(8,1.4,[41,53,60],69),(12,1.6,[64,69],60)],
          [(0,1.8,[43,53,59],62),(4,1.4,62,46),(7,2,[48,55,64,71],70),(11,1.5,74,43)]],
         roll=26,swing=18,pedal=[(16,31),(32,47),(48,63),(64,79),(80,87),(88,95),(96,103),(104,111),(112,118),(119,126)]),
    line('','','0/76/2.5/24 3/79/1.3/39 5/83/3.7/61 10/81/2.5/41 14/76/1.4/27',
         '0/79/4/26 6/76/2/21','','8/74/2/31 11/76/3/52',
         '0/76/2/32 3/79/1.2/58 5/83/2/78 8/84/3.5/87 12/81/2/51',
         '0/79/3.4/39 4/77/2/31 7/76/5.8/22',swing=18),
    line('','','','0/69/2.5/24 3/72/1/41 5/76/3/65 9/74/2.3/43 12/72/3/29',
         '0/69/5/30 7/65/2/24','4/67/2/27 8/68/3/37 12/71/2/54',
         '0/72/2/30 3/76/1.3/43 5/79/2/58 8/81/3.5/69 12/76/2/42',
         '0/74/3/38 4/71/2/26 7/67/5/24',swing=18),
    line('','','','','0/65/2/21 3/69/1.3/35 5/72/3/51 9/69/2.5/34 12/65/3/23',
         '0/62/3/25 4/65/2/32 8/68/2/42 11/71/2.7/49',
         '0/64/4/36 5/67/2/48 8/69/3/52 12/65/2/31',
         '0/62/3/26 4/59/2/20 7/60/4/18',swing=18)]

# Viola presents the same bow stroke twice. Cello answers in contrary motion.
bow='0/69/9/102 10/72/1.5/82 12/71/2/94 14/67/1.8/81'
rosin=[
    line(bow,bow,'0/65/4.5/96 5/69/1.7/80 7/74/6/108 14/72/1.7/94',
         '0/71/3/89 3/67/1.6/85 5/64/3/95 8/69/7/100',
         wheel=[(18,22,118,25),(40,43,82,45),(58,61,103,63)]),
    line('','10/45/3/94 14/47/1.8/86','0/50/6/106 6/48/1.8/87 8/46/5/101 14/45/1.6/80',
         '0/44/4.5/101 5/40/2.7/88 8/45/7/110',wheel=[(33,36,76,38),(57,60,65,63)])]

# A single line climbs through three registers before the trio reunites.
def arco(root):
    return [(0,5,root,105),(5,1,root+7,85),(7,2.5,root+10,101),(10,1.7,root+9,90),(12,3.6,root+5,98)]
strings=[
    part([[],[],arco(76),[(0,3,79,89),(3,1.5,81,85),(5,2,83,94),(7,3,86,106),(10,1.8,84,89),(12,3.5,83,92)],
          [(0,4,81,99),(4,2,79,87),(6,3,78,89),(9,2,74,84),(12,3.6,76,99)],
          [(0,3,72,89),(3,2,71,85),(5,2,69,90),(7,7,71,96)]]),
    part([[],arco(64),[],[(0,4,64,86),(5,2,67,82),(7,4,69,96),(12,3.5,67,82)],
          [(0,5,66,91),(6,2,62,86),(9,2,59,84),(12,3.5,64,91)],
          [(0,4,60,94),(5,2,62,89),(7,7,64,87)]]),
    part([arco(40),[],[],[(0,6,40,98),(7,4,43,93),(12,3.5,47,94)],
          [(0,5,38,101),(6,2,45,92),(9,2,47,88),(12,3.5,36,102)],
          [(0,4,45,99),(5,2,47,91),(7,7,40,103)]])]

# BWV 1007, Prelude, mm. 1–4. Give the bass time to ring under the
# string crossings. Stop on the downbeat of m. 5 (Jan Vogler edition).
def prelude():
    bars=[]
    for bar,(middle,top,neighbor) in enumerate(((50,59,57),(52,60,59),(54,60,59),(55,59,57))):
        notes=[]
        for half in range(2):
            last=54 if bar==3 and half else middle
            keys=(43,middle,top,neighbor,top,middle,top,last)
            strength=(0,5,10,-4)[bar]-5*half
            for i,note in enumerate(keys):
                start=8*half+i+(0,.08,.09,.06,.02,.01,-.02,0)[i]
                length=(2.35,1.18,.93,.92,1.08,.9,1,.88)[i]
                # Slur the upper three notes on the repeat only.
                if half and i in (2,3):
                    length=1.06
                velocity=(101,78,92,68,85,65,76,61)[i]+strength
                if bar==3 and half:
                    start+=max(0,i-4)**2*.014
                    velocity-=2*i
                notes.append((start,length,note,velocity))
        bars.append(notes)
    bars.append([(0,9,43,81)])
    return part(bars)

# Four statements, then interlocking answers and a rolled D6/9.
call=[(0,2,62,106),(2,1,69,82),(3,1,72,65),(5,2,76,102),(8,1,74,89),
      (9,1,69,74),(11,2,65,91),(14,1,64,64),(15,0.75,60,71)]
def statement(index,octave,answer,chord,roll=0):
    bars=[[] for _ in range(4)]
    bars[index]=[(t,d,n+12*octave,v) for t,d,n,v in call]
    return part(bars+[answer,chord],roll=roll)

inlay=[
    statement(0,0,[(3,1,60,76),(10,1,64,74),(12,2,67,93),(15,0.7,69,62)],
              [(4,1,60,74),(6,1,61,79),(7,1,64,87),(8,5,66,99)]),
    statement(1,-1,[(0,2,(50,57),93),(6,2,(53,60),87)],
              [(0,2,(46,53),95),(8,5,(50,57),99)],16),
    statement(2,0,[(2,2,76,80),(5,2,79,91),(11,2,76,74)],
              [(0,3,(69,76),85),(3,1,72,67),(5,2,67,78),(8,6,(71,76),83)],24),
    statement(3,2,[(8,2,105,85),(14,1,98,70)],[(8,6,105,78)])]
# Preserve the same velocities and strike points within each pair.
facets=[part([[(t,d,n+24*(i//2),v) for t,d,n,v in call] if i==j else []
              for j in range(4)]) for i in range(4)]
# Same touch across eight registers. Only the closing chord uses the pedal.
compass=part([[(0,3,a,48),(4,4,a,103),(9,1.6,a+2,70),(11,4,a+3,85)]
              for a in range(21,106,12)]+[
    [(0,4,(57,64,72,83),91),(5,2,81,66),(7,1,76,58),
     (8,6,(33,52,59,60,67,76,81),80)]],roll=26,pedal=[(136,142)])
scores={'Compass': [compass], 'Inlay': inlay, 'Facets': facets,
        'Prelude': [prelude()],
        'BowStudy': [prelude()],
        'Arco': strings,
        'Rosin': rosin,
        'Nocturne': nocturne,
        'Octet': octet,
        'Parade': parade,
        'Serenade': serenade,
        'Dulcet': dulcet,
        'KitFlight': [flight]*4,
        'SugarKeys': [part([[(0,63.5,60,102)],[],[],[]]),beats([[0,6,11],[0,5,10],[0,7,10],[0,3,11,14]],20,'light')],
        'Soundcheck': [beats([[0,6,9,14],[0,3,8,10],[0,6,11,14],[0,7,9,11]],26,'break')],
        'Sesame': [wafer],
        'SugarYeast': [wafer]}

def arrange(name,project):
    bpm=float(re.search(r'TEMPO (\S+)',project)[1])
    clips=iter(scores[name])
    def replace(match):
        clip=next(clips)
        ticks=sum(map(int,re.findall(r'E (\d+) ',clip)))
        assert abs(ticks/960*60/bpm-float(match[2]))<1e-6,name
        return match[1]+clip
    result=re.sub(r'(      LENGTH (\S+)\n(?:(?!    <ITEM).)*?HASDATA 1 960 QN\n)(?:        E [^\n]+\n)*',
                  replace,project,flags=re.S)
    assert next(clips,None) is None,name
    return result

if __name__=='__main__':
    examples=Path(__file__).resolve().parents[1]/'Examples'
    assert set(scores)=={p.stem for p in examples.glob('*.RPP') if '<SOURCE MIDI' in p.read_text()}
    for name in scores:
        path=examples/(name+'.RPP')
        result=arrange(name,path.read_text())
        if '--demo' in sys.argv and result!=path.read_text():
            path.write_text(result)
        assert path.read_text()==result,name
    print(len(scores),'MIDI projects checked')

"""Petit Fours demo scores. Each bar is 16 sixteenths at 960 PPQ."""
from pathlib import Path
import re
import sys

# Each gesture is (start, duration, note or voicing, velocity).
# Late sixteenths and rolled attacks are deliberate, never randomized.
def part(bars, swing=0, roll=0, wheel=()):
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

def chords(voicings,rhythm,roll=20):
    return part([[(s,d,keys,v) for s,d,v in rhythm[i%len(rhythm)]]
                 for i,keys in enumerate(voicings)],roll=roll)

# Candy Rush: clipped pickup, answer on the weak beats, then a stop.
candy=[
 line('2/76/1.4/93 5/79/2/103 8/81/3.4/96 13/76/1/74 15/74/.7/66',
      '0/72/4.6/94 6/74/1.4/78 9/76/1.6/85 12/67/2/70',
      '2/76/1.4/90 5/79/2/100 8/83/2/94 11/84/2/104 14/79/1/78',
      '0/81/5/105 7/76/1/78 9/74/1/74 10/72/2/89 13/71/1/68'),
 chords([(57,64,67,72),(55,60,64,71),(55,59,62,69),(57,60,64,67)],
        [[(0,2,74),(6,1.3,60),(11,2,70)],[(2,2.5,68),(8,2,77),(14,1,54)],
         [(0,3,75),(6,1,65),(13,2,63)],[(2,3,70),(6,1.4,59),(10,2,75)]],8),
 line('0/41/5/103 6/41/1/72 9/53/2/87 12/48/2.5/81',
      '0/40/3/99 4/47/1/73 6/52/3/92 11/40/2/83 14/42/1.5/69',
      '0/43/4/98 6/50/2/84 10/43/1/73 12/55/2/87 15/44/.7/65',
      '0/45/5/104 6/40/1.5/76 9/45/3/88 14/43/1/68'),
 line('0/84/1/64 11/88/1/56 12/84/.8/46','5/79/1/60 11/83/.7/58 14/86/1/63',
      '0/86/1/61 3/83/1/50 14/86/1/63','5/84/1/65 6/88/1/48 12/79/1/57')]
# Sorbet: D minor, half-time bass against a displaced hook. Give the
# slow Ice Halo attack room to bloom in the gaps between lead gestures.
sorbet=[
 line('0/69/2.6/102 3/72/1.4/80 6/76/5/109 12/74/1.6/84 15/69/.8/66',
      '1/67/4/91 6/69/1.4/78 8/72/2.7/101 13/67/1/71',
      '0/69/2.6/98 3/72/1.4/83 6/76/2.4/105 9/77/1/92 11/76/1/76 12/74/3/97',
      '2/73/2/88 5/69/3.5/96 10/67/1/69 11/65/1/74 12/64/2.5/82',swing=17),
 chords([(53,57,62,65),(52,55,60,64),(53,57,60,64),(52,55,58,61)],
        [[(2,2,74),(5,1,59),(11,3,76)],[(0,3,76),(7,1,60),(12,2,73)],
         [(2,2,70),(5,1,61),(10,3,75)],[(0,1.5,69),(4,2,75),(9,1,60)]],14),
 line('0/34/6/106 7/46/1/73 10/34/3/89 14/41/1/68',
      '0/36/3/103 5/43/2/75 8/36/5/95 14/37/1.5/72',
      '0/38/6/108 7/50/1/75 10/38/2/90 13/36/2/80',
      '0/33/4/98 6/40/1/73 8/45/3/91 12/33/1.5/80'),
 part([[(0,10,74,60),(4,10,77,54),(8,7,81,49)],[(0,12,79,51),(6,9,76,59)],
       [(0,12,77,61),(4,10,81,54),(8,7,84,47)],[(0,9,76,56),(3,8,73,52)]])]

# Eight-bar trios. Harmony is written as bass + upper voices. The pluck
# chooses chord tones by index. Phrase endings and bass pickups vary by bar.
def trio(harmony,patterns,phrase,comp,bottom,swing):
    melodic=[]
    bass=[]
    pads=[]
    for i,index in enumerate(phrase):
        root,*upper=harmony[index]
        pads.append([(s,d,upper,v) for s,d,v in comp[i%len(comp)]])
        melodic.append([(s,d,upper[k%4]+12*(k//4),v)
                        for s,k,d,v in patterns[i%len(patterns)]])
        low=[(s,d,root+offset,v) for s,offset,d,v in bottom[i%len(bottom)]]
        if i in (2,6):
            target=harmony[phrase[i+1]][0]
            low.append((15,.65,target-1,58))
        bass.append(low)
    return [part(pads,roll=26),part(melodic,swing),part(bass,swing//2)]

soft=[[(0,13,64)],[(1,10,59),(12,3,48)],[(0,14,65)],[(0,10,57)]]
broken=[[(0,5,68),(9,4,55)],[(2,5,63),(10,3,55)],[(0,8,66),(11,3,53)],[(1,11,60)]]
walk=[[(0,0,6,92),(8,7,2,74),(11,12,2,81)],[(0,0,9,88),(12,7,2,72)],
      [(0,0,4,96),(6,7,1.5,78),(9,12,4,83)],[(0,0,11,89)]]
skip=[[(0,0,3,94),(5,12,1.4,70),(8,0,4,87),(14,7,1,69)],
      [(0,0,6,93),(7,7,1,65),(10,12,3,81)],[(0,0,5,96),(6,12,2,77),(10,7,3,82)],
      [(0,0,4,97),(6,7,2,76),(9,0,3,83)]]
# Glass carries a descending top line over a rising bass.
sprout=trio([(41,57,60,64,72),(43,55,59,62,69),(45,55,60,64,67),(40,55,59,62,64),
             (38,53,57,60,64),(43,53,57,60,62),(36,52,55,59,64)],
 [[(2,2,2,77),(5,3,3,91),(10,1,1,60),(12,2,2,72)],
  [(0,3,4,84),(7,2,2,73),(11,1,1,64),(14,0,1,55)],
  [(2,2,2,79),(5,3,2,90),(8,5,2,88),(12,3,2,69)],
  [(0,2,5,82),(7,1,2,64),(10,0,3,70)]],
 [0,1,2,3,4,0,5,6],soft,walk,30)
tide=trio([(38,57,60,64,65),(41,57,60,64,67),(43,58,62,65,69),(34,53,57,60,62),(36,52,55,58,62)],
 [[(1,3,2,78),(4,2,1,56),(6,1,3,87),(11,3,2,68)],
  [(2,2,2,73),(6,3,2,83),(9,4,1,62),(12,2,2,78)],
  [(1,3,2,83),(4,2,1,65),(6,1,2,75),(9,0,1,55),(12,1,2,74)],
  [(2,0,2,70),(6,2,5,86)]],
 [0,1,2,3,0,4,3,4],broken,skip,6)
mousse=trio([(39,55,58,62,65),(38,53,57,60,65),(36,51,55,58,62),(34,53,57,62,65),(41,55,58,63,67)],
 [[(0,3,3,77),(5,2,2,67),(10,1,2,56)],[(4,1,2,62),(7,2,2,71),(10,3,3,80)],
  [(0,4,3,75),(5,3,2,61),(10,2,2,56)],[(3,2,3,70)]],
 [0,1,2,3,0,4,1,2],soft,walk,42)
mint=trio([(42,57,61,64,68),(38,54,57,61,64),(45,56,59,61,64),(40,56,59,62,66),(37,53,56,59,62)],
 [[(0,3,2,92),(3,1,1,62),(5,2,2,74),(10,3,2,82),(13,5,1,60)],
  [(0,4,4,86),(6,3,1,63),(8,2,2,73),(12,1,3,70)],
  [(0,3,2,90),(3,1,1,64),(5,2,2,75),(9,4,1,83),(11,5,2,90),(14,4,1,70)],
  [(2,3,4,86),(8,1,1,60),(10,2,2,73)]],
 [0,1,2,3,0,1,3,4],broken,walk,24)
garden=trio([(36,55,58,62,63),(32,55,58,60,63),(41,56,60,63,67),(43,53,56,59,62),(39,55,58,62,65)],
 [[(3,0,1,63),(5,2,2,75),(8,3,4,87),(14,2,1,56)],
  [(0,1,2,72),(4,3,2,82),(7,4,3,86),(12,2,2,64)],
  [(3,0,1,62),(5,2,2,74),(8,3,2,83),(11,4,2,89),(14,3,1,69)],
  [(0,2,4,80),(6,1,2,68),(10,0,3,62)]],
 [0,1,4,2,0,1,2,3],soft,skip,36)
sprig=chords([(48,55,59,64),(47,55,62,66),(45,52,59,67),(43,50,57,64),
              (41,52,57,60),(40,50,55,59),(38,53,57,64),(43,53,57,60)],soft,46)

# Solo studies. Let the modulator finish a cycle before the next attack.
bloom=part([[(0,14,45,83),(2,11,(60,64,71),62),(13,2,69,50)],
            [(0,11,(41,57,64,67),67),(12,3,(60,64),49)],
            [(0,14,38,82),(3,10,(53,60,64),66),(14,1,65,53)],
            [(0,7,(40,55,59,64),70),(8,6,(56,62,65),58)]],roll=36)
lilac=part([[(0,12,(46,53,60,65),66),(9,6,69,51)],
            [(0,15,45,78),(3,10,(52,60,67),61)],
            [(0,14,(43,50,58),71),(5,8,65,55),(11,4,69,48)],
            [(0,8,(41,53,57,64),67),(10,4,(55,60),51)]],roll=72)
assort=chords([(50,57,60,64),(53,60,64,69),(48,55,59,64),(43,53,57,62)],
              [[(0,2,82),(5,1,57),(8,4,70)],[(2,4,80),(9,1,55),(12,2,71)],
               [(0,6,84),(7,1,54),(10,3,67)],[(2,2,65),(6,5,72)]],12)
coulis=chords([(46,53,57,62,65),(45,52,55,60,64),(50,57,60,64,65),(43,53,57,60,64)],
              [[(0,5,84),(7,2,61),(11,3,73)],[(2,4,71),(8,3,64),(14,2,54)],
               [(0,7,81),(10,2,65),(13,2,52)],[(1,4,76),(7,5,67)]],14)
wafer=line('0/48/6/93 7/55/1/64 10/62/4/75','0/63/3/84 5/58/6/72 13/55/2/56',
             '0/48/4/92 6/55/2/64 9/65/4/82 14/63/1/66','0/62/6/78 8/55/2/59 11/50/4/67',swing=26)
prism=line('0/60/2/93 3/67/1/63 5/70/3/82 9/74/1/67 11/75/4/98',
           '1/74/2/78 4/70/2/69 7/67/3/86 12/62/2/60',swing=38)
praline=line('0/60/2/101 3/67/1/69 5/71/2/88 8/76/3/97 12/74/1/65 14/67/1/73',swing=28)
cinnamon=part([[(0,29,(43,50,58,65),73)],[],[(0,29,(39,50,55,62),69)],[]],
            roll=48,wheel=[(0,16,127,32),(32,48,127,64)])
# Four held notes acquire vibrato after the pickup.
expression=line('0/60/2/69 3/64/11/90','0/67/2/76 3/69/10/98 14/67/1/58',
                '0/64/12/85 13/62/2/68','0/59/2/61 3/60/11/82',
                wheel=[(6,13,111,15),(22,28,127,30),(35,43,94,45),(55,61,116,63)])
rack=line('0/50/14/86','0/57/6/68 8/60/7/79','0/55/15/80','0/53/9/73 11/52/4/61')
mosaic=line('0/41/10/94 12/53/3/63','0/48/14/80','0/43/6/87 8/50/7/72','0/45/12/96')
orchard=line('0/50/15.8/85','0/48/11/72 12/55/3/60','0/43/15.8/89','0/45/7/76 8/48/6/69')
petals=chords([(50,57,64),(48,55,62),(46,53,62),(45,52,61)],
              [[(0,14,72)],[(1,11,60)],[(0,15,79)],[(0,12,65)]],245)
pollen=line('0/53/5/86 7/60/6/70','0/63/9/80 11/62/3/61','0/58/4/74 5/60/8/89','1/55/11/70',swing=30)
parfait=[
 chords([(53,60,64),(52,59,62),(50,57,60),(48,55,59),(46,53,57),(48,55,58),(50,57,60),(52,55,59)],
        [[(0,13,60)],[(0,10,55)],[(0,14,65)],[(1,9,56)]],116),
 line('8/50/6/76','4/52/4/65 10/47/5/74','6/50/9/82','4/45/3/67 8/48/6/73',
      '8/43/7/77','2/48/5/70 10/43/4/59','4/50/10/80','4/52/4/68 10/47/4/58')]

# Hold a single key through the first opening, then answer an octave higher.
unfold=line('0/50/30/92','','0/62/6/75 7/65/5/82 13/64/2/64','0/57/15/88',
            wheel=[(3,17,127,29),(33,42,90,47),(49,56,127,63)])

sundae=part([[(0,2,(46,53,62),77),(5,1,69,64),(8,2,65,73),(14,1,60,49)],
             [(0,4,(45,55,60,64),72),(7,1,67,59),(10,2,64,68)],
             [(0,3,(50,57,65),81),(5,1,72,62),(8,2,69,76),(11,1,64,51)],
             [(1,2,(43,53,60,65),69),(6,2,62,60),(9,2,57,53)]],swing=24,roll=18)

dip_key=part([[(i,0.75,n,vel) for i,n,vel in hits] for hits in [
    [(0,34,112),(6,34,81),(8,34,106),(14,41,76)],
    [(0,33,110),(7,33,88),(10,40,94)],
    [(0,38,114),(6,38,79),(8,38,103),(11,45,74)],
    [(0,36,109),(5,36,72),(8,36,99),(14,33,78)]]],swing=20)
dip_pad=part([[(0,15,(53,57,60,64),78)],[(0,14,(52,55,60,64),74),(14,2,67,46)],
              [(0,15,(53,57,60,65),79)],[(0,10,(52,55,58,62),73),(11,4,(55,60,64),64)]],roll=12)

honey_twist=part([[(0,1.5,50,88),(3,1,62,64),(6,2,57,77),(11,1,65,59),(14,1,64,63)],
                  [(0,3,46,85),(6,1,53,72),(9,2,60,68),(14,1,57,53)],
                  [(0,2,43,86),(3,1,55,63),(6,2,62,78),(10,1,65,58),(13,2,64,64)],
                  [(0,3,45,85),(5,1,52,61),(8,2,61,71),(11,1,64,65),(14,1,55,51)]],swing=28)
reel_cream=part([[(2,8,(53,60,64,69),61),(12,3,(60,65,72),54)],
                 [(1,9,(53,57,62,65),64),(12,3,(57,60,69),52)],
                 [(2,10,(53,58,62,69),60),(13,2,(58,65,70),51)],
                 [(1,6,(55,61,64,70),62),(8,6,(55,61,64,69),53)]],roll=27)

def beats(kicks, swing, style):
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
        if i==3: hits.extend([(13,.3,50,78),(14,.4,43,87),(15,.3,37,73)])
        if i==0 and style=='break': hits.append((0,.4,49,61))
        bars.append(hits)
    return part(bars,swing=swing)

honey_beat=beats([[0,6,8,11],[0,6,9,14],[0,6,8,10],[0,5,8,11]],28,'break')
dip_beat=beats([[0,6,8,14],[0,7,10],[0,6,8,11],[0,5,8,14]],20,'pocket')
sundae_beat=beats([[0,7,10],[0,6,11],[0,5,8],[0,6,9]],24,'light')

rush_lead=line(
    '0/76/1.4/98 3/71/.7/78 5/74/1/93 7/78/2/102 11/76/.7/84',
    '2/71/1/88 5/69/.7/78 6/67/2/97 10/64/1.5/81 15/71/.7/72',
    '0/76/1.4/98 3/71/.7/78 5/74/1/92 7/81/2.5/104 11/78/.7/84 13/76/1/89',
    '2/74/1/92 5/71/.7/81 6/69/2/92 10/66/1.5/79',swing=22)
rush_bass=line(
    '0/40/4.3/108 6/40/1/90 9/47/1.5/93 12/38/2/84',
    '0/36/5/110 7/36/1/84 9/43/2/95 14/35/1/75',
    '0/33/4.3/112 6/45/1/83 9/40/1.5/95 12/43/2/91',
    '0/38/4.5/110 6/38/1/93 8/35/3/103 11/47/1/81',swing=22)
rush_beat=beats([[0,6,9,14],[0,3,9,11],[0,6,9,13],[0,6,8,11]],22,'break')

# Cafe Creme: swung minor ninth stabs, a chromatic pickup and a bar of space.
cafe_keys=chords([(56,60,63,67),(55,58,62,65),(53,56,60,63),(55,59,62,68)],
    [[(0,2.4,88),(5.1,1.2,69),(7.1,3.2,96),(14,1,67)],
     [(2,1.6,76),(5.1,3.3,94),(11.1,1.8,73)],
     [(0,2.4,86),(5.1,1.2,70),(7.1,3.2,95),(12,2.6,80)],
     [(2,1.5,76),(5.1,2.6,93),(10,1.4,81)]],roll=10)
cafe_low=line(
    '0/41/4.4/108 6/41/.7/73 7/48/2/94 11/39/1/78 14/40/1/84',
    '0/39/3/105 5/46/1.6/93 8/39/3/102 13/38/.8/79 15/37/.7/81',
    '0/37/4/108 6/44/.7/90 7/49/2/82 11/44/2/88 14/37/1/87',
    '0/36/3/110 5/43/2.4/92 8/36/3.4/94 14/39/.8/76 15/40/.7/84',swing=29)
cafe_drums=beats([[0,6,9],[0,5,8,14],[0,7,10],[0,5,8,11]],29,'break')

pastry=part([
    [(0,2,45,102),(3,0.8,52,72),(6,1.5,(60,64,71),83),(9,2,45,100),(13,1,55,70),(15,0.7,56,65)],
    [(0,3,41,98),(5,1.5,(57,60,64),90),(8,1,48,75),(10,2,52,85),(14,1.5,55,76)],
    [(0,1.5,43,102),(3,1,50,75),(6,2,(59,62,69),85),(9,1.5,43,94),(12,1,55,72),(14,1,54,61)],
    [(0,2,40,102),(4,1,47,68),(6,2,(56,62,65),87),(10,1,47,79),(13,1,52,84),(15,0.6,44,70)]
],swing=27,roll=14)
scores={'Patisserie':[pastry,beats([[0,6,9],[0,5,10],[0,6,9,14],[0,6,11]],27,'light')],
        'Soundcheck':[beats([[0,6,9,14],[0,3,8,10],[0,6,11,14],[0,7,9,11]],26,'break')],
        'CafeCreme':[cafe_keys,cafe_low,cafe_drums],'SugarRush':[rush_lead,rush_bass,rush_beat],'HoneyTwist':[honey_twist,reel_cream,honey_beat],'SugarDip' :[dip_key,dip_pad,dip_beat],'PralineSundae' :[sundae,sundae_beat],'Unfold':[unfold],'CandyRush':candy*2,'MintSorbet':sorbet,'MintGarden':mint,'Sprout':sprout,
        'Mousse':mousse,'Tide':tide,'SproutSprig':[sprig]*2,'CharlotteGarden':garden,
        'Assort':[assort],'Coulis':[coulis],'Bloom':[bloom],'Lilac':[lilac],'Wafer':[wafer],'SugarYeast':[wafer],
        'Prism':[prism]*2,'Praline':[praline]*4,'Cinnamon':[cinnamon],
        'CharlotteExpression':[expression],'CharlotteRack':[rack],'CharlotteOrchard':[orchard],
        'CharlottePetals':[petals],'CharlotteMosaic':[mosaic],'CharlottePollen':[pollen],
        'CharlotteParfait':parfait}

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

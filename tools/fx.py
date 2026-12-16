"""Single source for the time, space and cleanup FX, rack controls and standalone wrappers."""
from pathlib import Path
import sys

sys.dont_write_bytecode=True
from product import Dial, Product, panels, render_panel

root=Path(__file__).resolve().parents[1]/'Effects'
# Low, high, increment, unit, logarithmic.
ranges={
    'ms':(1,1500,0.1,'ms',True), 'feedback':(0,92,1,'%',False),
    'percent':(0,100,1,'%',False), 'slice':(20,750,1,'ms',True),
    'pitch':(-12,12,0.1,'st',False), 'window':(15,150,1,'ms',True),
    'hz':(-500,500,0.1,'Hz',False), 'beats':(0.125,2,0.125,'beats',False),
    'hold':(0,100,1,'%',False), 'scatter':(0,450,1,'ms',False),
}
ranges.update({
    'root':(55,1760,0.1,'Hz',True), 'quality':(2,80,0.1,'Q',True),
    'speed':(0.2,9,0.1,'Hz',True), 'split':(250,1600,1,'Hz',True),
    'drive':(0,36,0.1,'dB',False), 'tone':(800,9000,1,'Hz',True),
    'trim':(-24,12,0.1,'dB',False), 'carrier':(55,440,0.1,'Hz',True),
    'release':(10,350,1,'ms',True), 'model':(0,3,1,'',False),
    'dc':(2,40,0.1,'Hz',True), 'mains':(45,65,0.1,'Hz',False),
    'floor':(-90,-18,1,'dB',False), 'range':(0,36,1,'dB',False),
})
# IDs 33..50 are stable in saved rack patches.
items=[
 ('Madeleine','ms delay','Time:ms Feedback:feedback Mix:percent',
  [320,35,32],[('Slap',92,12,24),('Dotted',375,46,34),('Last Train',720,64,38)]),
 ('Millefeuille','Multi tap','Early:ms Feedback:feedback Mix:percent Middle:ms Late:ms Spread:percent',
  [125,24,42,250,375,80],[('Triplet',167,35,40,333,500,72),('Pan Parade',75,28,48,225,450,100),('Courtyard',29,18,30,51,83,45)]),
 ('Tatin','Reverse','Slice:slice Feedback:feedback Mix:percent',
  [240,24,44],[('Turn Back',480,18,60),('Glass Rain',72,45,46),('Inhale',680,32,72)]),
 ('Macaron','Pitch shift','Pitch:pitch Window:window Mix:percent',
  [7,60,55],[('Octave',12,55,100),('Velvet Bass',-12,100,85),('Double',0.2,45,48)]),
 ('Fizz','Freq shift','Shift:hz Mix:percent',
  [32,55],[('Slow Spin',0.7,50),('Tin Roof',145,75),('Low Orbit',-65,100)]),
 ('Opera','Harmony','VoiceA:pitch VoiceB:pitch Mix:percent Window:window Balance:percent',
  [4,7,45,70,50],[('Minor',3,7,50,65,50),('Open Fifth',-5,7,55,90,45),('Wide',-0.2,0.2,45,45,50)]),
 ('Pralinette','Repeat','Length:beats Hold:hold Mix:percent',
  [0.25,0,100],[('Flutter',0.125,100,90),('Skip',0.5,100,100),('Bar Half',2,100,85)]),
 ('Gelato','Freeze','Slice:slice Hold:hold Mix:percent Pitch:pitch',
  [180,0,100,0],[('Ice Bell',260,100,90,12),('Snow',90,100,100,0),('Deep Frost',420,100,94,-12)]),
 ('Confetti','Live grains','Size:window Pitch:pitch Mix:percent Lookback:slice Scatter:scatter',
  [85,7,45,160,180],[('Sparks',36,12,52,110,260),('Paper Sky',120,-5,65,240,375),('Dust',18,3,55,55,75)]),
 ('Chime','Resonator','Root:root Focus:quality Mix:percent',
  [220,28,42],[('Porcelain',440,65,55),('Bronze',110,48,60),('Tinkle',880,36,35)]),
 ('Eclair','Formant','Vowel:percent Focus:quality Mix:percent Shift:pitch',
  [25,7,75,0],[('Ah',0,9,85,0),('Icy',50,12,88,4),('Ooh',100,6,95,-3)]),
 ('Roulade','Rotary','Speed:speed Depth:percent Mix:percent Split:split',
  [4.6,70,85,800],[('Chorale',0.7,52,100,720),('Fast',6.8,85,100,900),('Wobble',3,100,58,510)]),
 ('Brioche','Amp','Drive:drive Tone:tone Mix:percent Bias:percent Output:trim',
  [12,3800,100,45,-2],[('Clean',3,5900,100,18,-1),('Crust',19,3500,100,65,-4),('Char',32,2300,95,82,-6)]),
 ('Chantilly','Vocoder','Pitch:carrier Release:release Mix:percent Key:percent Output:trim',
  [110,68,90,0,6],[('Choir',220,160,85,0,8),('Robot',82.4,34,100,0,6),('Key 3+4',110,85,100,100,9)]),
 ('Ganache','Convolution','Model:model Trim:trim Mix:percent',
  [1,-6,30],[('Cab',0,-9,100),('Parlour',1,-4,42),('Gallery',2,-7,55)]),
 ('Skim','DC cut','Cutoff:dc Mix:percent',
  [8,100],[('Offset',3,100),('Subsonic',16,100),('Rumble',35,100)]),
 ('Decaf','Hum removal','Mains:mains Focus:quality Mix:percent Harmonics:percent',
  [50,42,100,75],[('East Japan',50,50,100,95),('West Japan',60,50,100,95),('Fundamental',60,35,100,0)]),
 ('Clarify','Noise reduction','Threshold:floor Range:range Mix:percent Release:release',
  [-52,12,100,125],[('Room Tone',-60,8,100,180),('Amp Hiss',-46,16,95,100),('Short Tails',-38,24,100,40)]),
]

# Only the rack dispatcher needs the serialized FX number.
processors = {
    'Madeleine': 'pf_delay',
    'Millefeuille': 'pf_multitap',
    'Tatin': 'pf_reverse',
    'Macaron': 'pf_pitch_shift',
    'Fizz': 'pf_frequency_shift',
    'Opera': 'pf_harmony',
    'Pralinette': 'pf_repeat',
    'Gelato': 'pf_freeze',
    'Confetti': 'pf_live_grains',
    'Chime': 'pf_resonator',
    'Eclair': 'pf_formant',
    'Roulade': 'pf_rotary',
    'Brioche': 'pf_amplifier',
    'Chantilly': 'pf_vocoder',
    'Ganache': 'pf_impulse',
    'Skim': 'pf_dc_cut',
    'Decaf': 'pf_hum_notch',
    'Clarify': 'pf_multiband_expander',
}


def call(i,args,rack=True):
    p = mapped[i-33]
    assert len(args) == p.count
    inputs = ['b','l','r'] if rack else ['0','spl0','spl1']
    if p.sidechain:
        args = args + ['key' if rack else '(spl2+spl3)*0.5']
    return processors[p.name]+'('+','.join(inputs+args)+')'

def controls(spec):
    return [s.split(':') for s in spec.split()]

def rack_rows():
    for name,title,spec,defaults,_ in items:
        fields=[]
        for (label,key),value in zip(controls(spec),defaults):
            lo,hi,_,_,log=ranges[key]
            norm=f'log({value}/{lo})/log({hi}/{lo})' if log else f'({value}-({lo}))/{hi-lo}'
            fields.append((label,norm,51+list(ranges).index(key)))
        yield name,title,fields

def mapping():
    out=['// Generated by tools/fx.py','@init']
    for key,(lo,hi,step,unit,log) in ranges.items():
        x=f'{lo}*({hi}/{lo})^v' if log else f'{lo}+{hi-lo}*v'
        if key=='model': x='floor(3*v+0.5)'
        if key=='beats': x='0.125*(1+floor(15*v+0.5))'
        out.append(f'function pf_fx_{key}_value(v) ({x};);')
    out.append('function pf_fx_label(fmt,v) (')
    for i,(key,(_,_,step,unit,_)) in enumerate(ranges.items(),51):
        fmt=display(step,unit)
        label=f'sprintf(#val,"{fmt}",pf_fx_{key}_value(v))'
        if key=='model': label='strcpy(#val,pf_ir_name(pf_fx_model_value(v)))'
        if key=='hold':label='strcpy(#val,v>=0.5 ? "Hold" : "Live")'
        out.append(f'  fmt=={i} ? {label} :')
    out.extend(['  strcpy(#val,"");',');','function pf_fx_slot(t,b,l,r,a,d,m,h,j,k,key) instance(left,right) ('])
    for i,(_,_,spec,_,_) in enumerate(items,33):
        args=[f'pf_fx_{key}_value({v})' for (_,key),v in zip(controls(spec),'admhjk')]
        out.append(f'  t=={i} ? this.'+call(i,args)+(' :' if i<32+len(items) else ';'))
    return '\n'.join(out+[');',''])

def display(step,unit):
    digits={1:0,0.1:1,0.125:3}[step]
    return f'%.{digits}f '+unit.replace('%','%%')

def ir_loader(index):
    return f'''pf_ir_last!=slider{index} ? (
  pf_ir_last=slider{index};
  pf_ir_length=pf_ir_load(file_open(slider{index}));
  pf_ir_version+=1;
);'''

def product(i,item):
    name,title,spec,defaults,presets=item
    fields=controls(spec)
    assert len(fields)==len(defaults)
    dials=tuple(Dial(label,value,*ranges[key]) for (label,key),value in zip(fields,defaults))
    return Product(name,i+23,"MLTAFDPGCHERBVOSKQ"[i-33],title,'stereo '+title.lower(),
                   dials,tuple(range(1,len(dials)+1)),tuple(presets),
                   clear=512 if i>41 else 64, latency=16 if i==45 else 0, sidechain=i==46)


mapped = [product(i,item) for i,item in enumerate(items,33)]
products = [p for p,_ in panels]+mapped


def standalone(i,p):
    name,title=p.name,p.caption
    fields=controls(items[i-33][2])
    n=p.count
    out=p.header()
    sliders=[];knobs=[];args=[]
    for idx,((label,key),dial) in enumerate(zip(fields,p.dials),1):
        lo,hi,step,unit,lg=dial.lo,dial.hi,dial.step,dial.unit,dial.log
        value=dial.default
        x=round(14+(idx-0.5)*576/n)
        if key=='model':
            for j,label in enumerate(['Cab','Room','Hall','File']):
                knobs.append(f'ui_choice(1,{j},1,{x-78+80*(j%2)},{178+36*(j//2)},78,"{label}");')
        elif key=='hold':
            knobs.extend([f'ui_choice(2,0,0,{x-50},178,102,"Live");',f'ui_choice(2,100,0,{x-50},214,102,"Hold");'])
        else:
            knobs.append(f'ui_knob({idx},{x},211,"{label}","{display(step,unit)}",{lo},{hi},{step},{value},{int(lg)});')
        if key in ('hold','beats','model'):
            args.append(f'slider{idx}')
        else:
            sliders.append(f'v{idx}+=k*(slider{idx}-v{idx});')
            args.append(f'v{idx}')
    out.append('// Generated by tools/fx.py')
    if i==47:
        out.append('slider5:/amp_models:none:IR file (File model)')
    deps=['math','lfo','delay']
    if i<=41: deps+=['time']
    elif i>47: deps+=['filter','dynamics','bands','cleanup']
    else:
        # The strip uses both the vowel and the impulse helpers.
        deps=['math','lfo','delay','osc','filter','dynamics','bands','saturation','space','fft','impulse']
    panel='time' if i<=41 else 'space' if i<=47 else 'cleanup'
    deps+=['preset','panel',panel+'-panel']
    out.extend(p.wiring(deps))
    out.extend(['@init',f'memset(0,0,{p.clear});','slew=pf_slew(0.008); first=1;','ext_tail_size=-1;'])
    if p.latency: out.append(f'pdc_bot_ch=0; pdc_top_ch=2; pdc_delay={p.latency};')
    if i==47: out.extend(['pf_ir_last=-999;','','@block',ir_loader(5)])
    expr=call(i,args,rack=False)
    out.extend(['','@sample','k=first ? 1 : slew; first=0;',*sliders,
        'fx.'+expr+';',
        'spl0=fx.left; spl1=fx.right;','','@gfx 604 304',
        f'ui_begin(604,304,"{name.upper()}","{title.upper()}",0.88,0.68,1,0.48,0.20,0.57,{n+1});',*p.bank()])
    return '\n'.join(out+['ui_factory(604);',f'ui_{panel}({i});','ui_panel(14,150,576,120);',*knobs,''])

if __name__=='__main__':
    outputs={'fx-map.jsfx-inc':mapping()}
    for p,panel in panels:
        outputs[p.name.lower()+'.jsfx']=render_panel(p,panel)
    for i,p in enumerate(mapped,33):
        outputs[p.name.lower()+'.jsfx']=standalone(i,p)
    for name,code in outputs.items():
        if '--check' in sys.argv:
            assert (root/name).read_text()==code,name
        elif not (root/name).exists() or (root/name).read_text()!=code:
            (root/name).write_text(code)

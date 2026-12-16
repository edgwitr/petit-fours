"""Standalone stereo products. No generated JSFX is an input here."""
from dataclasses import dataclass
from pathlib import Path

src = Path(__file__).resolve().parents[1] / 'src'


@dataclass(frozen=True)
class Dial:
    label: str
    default: float
    lo: float
    hi: float
    step: float
    unit: str
    log: bool = False

    def normalized(self):
        assert self.lo <= self.default <= self.hi and self.hi > self.lo, self
        if self.log:
            assert self.lo > 0
            return f'log({self.default:g}/{self.lo:g})/log({self.hi:g}/{self.lo:g})'
        return f'{self.default-self.lo:g}/{self.hi-self.lo:g}'

    def value(self):
        if self.unit in ('bits','beats'):
            return f'{self.lo:g}+{self.step:g}*floor({(self.hi-self.lo)/self.step:g}*v+0.5)'
        if self.log:
            return f'{self.lo:g}*({self.hi:g}/{self.lo:g})^v'
        return f'{self.lo:g}+{self.hi-self.lo:g}*v'

    def display(self):
        digits={1:0,0.1:1,0.01:2,0.25:2}[self.step]
        sign='+' if self.lo < 0 < self.hi and self.label != 'Angle' else ''
        return f'%{sign}.{digits}f {self.unit.replace("%","%%")}'.rstrip()


@dataclass(frozen=True)
class Choice:
    labels: tuple
    default: int = 0


@dataclass(frozen=True)
class Product:
    name: str
    order: int
    key: str
    caption: str
    tags: str
    dials: tuple
    inputs: tuple  # One-based slider numbers exposed to Studio.
    presets: tuple
    mode: str = ''
    choices: tuple = ()
    suffix: str = ''
    linear_sliders: tuple = ()  # Logarithmic knob, linear REAPER automation.
    clear: int = 0
    latency: int = 0
    sidechain: bool = False
    deps: tuple = ()
    pins: tuple = ('Left','Right')
    unitless_sliders: tuple = ()

    @property
    def ports(self):
        return {self.dials[i-1].label.lower(): i-1 for i in self.inputs}

    @property
    def count(self):
        return len(self.dials)+bool(self.mode)

    @property
    def buttons(self):
        return tuple(label+self.suffix for label in self.choices)

    def header(self):
        assert self.name.isalpha() and len(self.key) == 1 and '"' not in self.caption+self.key
        assert all(1 <= i <= len(self.dials) for i in self.inputs)
        assert len(self.ports) == len(self.inputs)
        assert bool(self.mode) == bool(self.choices)
        assert all(1 <= i <= len(self.dials) for i in self.linear_sliders)
        assert all(not any(c in label for c in ',|{}"') for label in self.buttons)
        lines = [f'desc:Petit Fours - {self.name}',
                 f'// Studio {self.order} {self.key} fx {" ".join(self.ports)} | {self.caption}',
                 'tags: '+self.tags]
        for i,d in enumerate(self.dials,1):
            assert d.lo <= d.default <= d.hi and d.lo < d.hi and d.step > 0
            assert not d.log or d.lo > 0
            unit = f' ({d.unit})' if d.unit and i not in self.unitless_sliders else ''
            curve = ':log' if d.log and i not in self.linear_sliders else ''
            lines.append(f'slider{i}:{d.default}<{d.lo},{d.hi},{d.step}{curve}>-{d.label}{unit}')
        if self.mode:
            lines.append(f'slider{self.count}:0<0,{len(self.choices)-1},1{{{",".join(self.choices)}}}>-{self.mode}')
        lines.append(f'slider{self.count+1}:0<0,1,1{{Chocolat,Whipped Cream}}>-Theme')
        return lines

    def wiring(self, deps):
        lines = [f'import {dep}.jsfx-inc' for dep in deps]
        lines.extend('in_pin:'+label for label in self.pins)
        if self.sidechain:
            lines.extend(['in_pin:Key L','in_pin:Key R'])
        return lines+['out_pin:'+label for label in self.pins]+['']

    def bank(self):
        defaults = tuple(d.default for d in self.dials) + ((0,) if self.mode else ())
        lines = ['ui_bank();']
        for name,*values in [('Init',*defaults), *self.presets]:
            assert len(values) == self.count and '"' not in name, (self.name,name)
            for d,v in zip(self.dials,values):
                assert d.lo <= v <= d.hi, (self.name,name,d.label,v)
            if self.mode:
                assert values[-1] in range(len(self.choices)), (self.name,name)
            lines.append(f'ui_entry("{name}"); '+''.join(f'ui_param({v}); ' for v in values)+'ui_end_entry();')
        return lines


sift = Product('Sift',15,'f','Stereo filter','filter stereo',(
    Dial('Cutoff',2400,30,18000,1,'Hz',True),
    Dial('Resonance',15,0,100,1,'%'),
    Dial('Mix',100,0,100,1,'%'),
), (1,2), (
    ('Velvet',850,32,92,0), ('Radio',1450,65,100,1), ('Air',3500,8,75,2),
), 'Pass', ('Low','Band','High'), suffix=' pass', linear_sliders=(1,), deps=('filter',))

coulis = Product('Coulis',37,'!','Single-band EQ','filter eq stereo',(
    Dial('Frequency',1000,20,20000,1,'Hz',True),
    Dial('Gain',0,-18,18,0.1,'dB'),
    Dial('Q',1,0.25,16,0.01,'',True),
), (1,2,3), (
    ('Body',110,3,0.71,1), ('Clear',340,-4,1.25,0),
    ('Glisten',7800,3,0.71,2), ('Hollow',920,0,4,3),
), 'Mode', ('Bell','Low shelf','High shelf','Notch'), deps=('filter',))


salt = Product('Salt',21,'a','VCA','routing',(
    Dial('Gain',100,0,100,0.1,'%'),
), (1,), (('Silence',0),('Half',50)), pins=('A Left','A Right'), unitless_sliders=(1,))

swirl = Product('Swirl',17,'w','Stereo rotation','stereo utility',(
    Dial('Angle',0,-45,45,0.1,'deg'), Dial('Mix',100,0,100,1,'%'),
), (2,), (('Lean Left',-15,100),('Lean Right',15,100),('Side / Mid',45,100)), deps=('stereo',))

bonbon = Product('Bonbon',18,'m','Ring modulation','ring modulation stereo',(
    Dial('Frequency',110,1,2000,0.1,'Hz',True), Dial('Mix',30,0,100,1,'%'),
), (1,2), (('Pulse',4,50),('Copper',220,75),('Glass',739.9,100)), linear_sliders=(1,), deps=('lfo',))

ripple = Product('Ripple',9,'7','Chorus','chorus stereo',(
    Dial('Rate',0.42,0.05,3,0.01,'Hz'), Dial('Depth',3.5,0,8,0.1,'ms'),
    Dial('Mix',45,0,100,1,'%'),
), (1,2,3), (
    ('Silk Doubler',0.18,1.2,32), ('Sea Glass',0.55,4.2,48),
    ('Worn Cassette',0.73,1.7,100), ('Deep Water',1.2,6.8,42),
), deps=('lfo','delay'))

twist = Product('Twist',7,'5','Phaser','phaser stereo',(
    Dial('Rate',0.23,0.02,4,0.01,'Hz'), Dial('Center',850,100,4000,1,'Hz',True),
    Dial('Sweep',2.7,0,4,0.1,'oct'), Dial('Mix',50,0,100,1,'%'),
), (1,2,3,4), (
    ('Slow Orbit',0.08,620,2.2,45), ('Funk Keys',0.67,1250,1.6,50),
    ('Low Tide',0.16,260,1.3,38), ('Laser Sweep',1.8,1700,3.1,52),
), deps=('filter','lfo'))


@dataclass(frozen=True)
class Panel:
    width: int
    height: int
    title: str
    color: str
    frame: tuple
    buttons: tuple
    knobs: tuple
    plot: str = ''
    hide: tuple = ()
    modulation: tuple = ()


panels = (
    (sift, Panel(480,250,'FILTER','1,0.78,0.49,0.51,0.27,0.09',
                 (50,162),(29,60,134,144),(149,96,240,384))),
    (coulis, Panel(500,328,'EQUALIZER','1,0.51,0.63,0.65,0.12,0.29',
                   (51,244),(24,59,113,113),(232,95,250,405),'plot.eel',(2,3))),
    (salt, Panel(520,210,'VCA','0.96,0.70,0.53,0.56,0.23,0.09',(50,122),(),(110,260))),
    (swirl, Panel(380,210,'ROTATE','0.56,0.85,1,0.11,0.32,0.53',(50,124),(),(111,104,276))),
    (bonbon, Panel(440,210,'RING MOD','1,0.78,0.49,0.51,0.27,0.09',(50,124),(),(111,119,321))),
    (ripple, Panel(480,310,'STEREO CHORUS','0.56,0.89,0.79,0.07843,0.39216,0.32941',
                   (49,105),(),(218,89,240,391),
                   modulation=('DELAY MODULATION','slider2/8*sin(ui_t*4*$pi+ui_ch*$pi/2)'))),
    (twist, Panel(480,310,'STEREO PHASER','0.95,0.68,0.91,0.53333,0.21569,0.46275',
                  (49,105),(),(218,70,184,296,410),
                  modulation=('SWEEP   /   LOG FREQUENCY','(log(slider2/800)/log(2)+slider3*sin(ui_t*4*$pi+ui_ch*$pi/2))/7'))),
)


def render_panel(product, panel):
    folder = src/product.name.lower()
    out = product.header()+product.wiring(('math',*product.deps,'preset','panel'))
    w,h = panel.width,panel.height
    top,height = panel.frame
    out.extend([(folder/'dsp.eel').read_text().rstrip(),'',f'@gfx {w} {h}',
                f'ui_begin({w},{h},"{product.name.upper()}","{panel.title}",{panel.color},{product.count+1});',
                *product.bank(),f'ui_factory({w});',f'ui_panel(14,{top},{w-28},{height});'])
    for i,label in enumerate(product.buttons):
        x,y,width,gap = panel.buttons
        out.append(f'ui_choice({product.count},{i},0,{x+gap*i},{y},{width},"{label}");')
    if panel.plot:
        out.append((folder/panel.plot).read_text().rstrip())
    if panel.modulation:
        caption,expr = panel.modulation
        out.append((src/'modulation.eel').read_text().format(caption=caption,expr=expr).rstrip())
    y,*positions = panel.knobs
    assert len(positions)==len(product.dials)
    for i,d in enumerate(product.dials,1):
        x = positions[i-1]
        fmt = d.display().replace('%+','%')
        knob = f'ui_knob({i},{x},{y},"{d.label}","{fmt}",{d.lo},{d.hi},{d.step},{d.default},{int(d.log)})'
        if panel.hide and i == panel.hide[0]:
            mode = panel.hide[1]
            out.extend([f'slider{product.count}!={mode} ? {knob} :',
                        f'  (ui_dim(); ui_text({x},{y},"{product.choices[mode]}",1,1););'])
        else:
            out.append(knob+';')
    return '\n'.join(out)+'\n'

"""Compile standalone manifests and EEL bodies. Effects/ is output only for JSFX."""
from dataclasses import dataclass
import json
import sys

from product import src, Choice, Dial


@dataclass(frozen=True)
class Standalone:
    name: str
    studio: list
    inputs: dict
    outputs: dict
    in_pin: list
    out_pin: list
    imports: list
    sliders: list
    tags: str = ''
    file: str = ''
    voices: int = 0
    clear: int = 0
    latency: int = 0
    presets: tuple = ()
    family: str = ''
    tail: str = ''
    colors: tuple = ()
    graph: int = 0
    hint: str = ''
    knobs: tuple = ()
    processor: str = ''
    memory: str = 'state'

    @property
    def sidechain(self):
        assert ('Key L' in self.in_pin) == ('Key R' in self.in_pin)
        return 'Key L' in self.in_pin

    @property
    def controls(self):
        if self.studio[2] not in ('instrument', 'rack'):
            return self.sliders.index(['Theme'])

    def dials(self):
        result = {}
        for i,row in enumerate(self.sliders,1):
            if len(row) < 5 or len(row) == 6 and row[5] != 'log':
                continue
            label,_,unit = row[0].partition(' (')
            label = {'Stereo phase':'Phase'}.get(label,label)
            unit = unit.rstrip(')') or {'Ratio':': 1','Gain':'%','Bits':'bits'}.get(label,'')
            result[i] = Dial(label,*row[1:5],unit,len(row)==6)
        return result

    def choice(self,index):
        _,default,lo,hi,step,labels = self.sliders[index-1]
        assert isinstance(labels,list) and (lo,hi,step)==(0,len(labels)-1,1)
        return Choice(tuple(labels),default)

    def header(self):
        order,key,role,caption = self.studio
        ports = [*self.inputs, *('+'+label for label in self.outputs)]
        lines = ['desc:Petit Fours - '+self.name,
                 ' '.join(['// Studio',str(order),key,role,*ports])+' | '+caption]
        if self.tags:
            lines.append('tags: '+self.tags)
        for label,index in {**self.inputs,**self.outputs}.items():
            assert 0 <= index < len(self.sliders)
            assert self.sliders[index][0].split()[0].lower()==label.lower(), (self.name,label)
        for i,row in enumerate(self.sliders,1):
            if row == ['Theme']:
                row = ['Theme',0,0,1,1,['Chocolat','Whipped Cream']]
            label,default,lo,hi,step,*options = row
            assert lo<=default<=hi and lo<hi and step>0, (self.name,row)
            suffix = ''
            if options:
                option, = options
                if option == 'log':
                    assert lo>0
                    suffix = ':log'
                elif option == 'targets':
                    suffix = '{@targets}'
                else:
                    assert isinstance(option,list) and (lo,hi,step)==(0,len(option)-1,1), row
                    suffix = '{'+','.join(option)+'}'
            lines.append(f'slider{i}:{default}<{lo},{hi},{step}{suffix}>-{label}')
        if self.file:
            lines.append(f'slider{len(self.sliders)+1}:{self.file}')
        lines.extend('import '+lib+'.jsfx-inc' for lib in self.imports)
        lines.extend('in_pin:'+pin for pin in self.in_pin)
        lines.extend('out_pin:'+pin for pin in self.out_pin)
        return '\n'.join(lines)+'\n\n'

    def bank(self, multiline=False):
        lines = []
        if not self.presets:
            return ''
        count = self.controls
        if count is None:
            # Instrument banks may cover only the first page of controls.
            count = next((len(row)-1 for row in self.presets if len(row)>1),0)
        assert count and count<=len(self.sliders), self.name
        for label,*values in self.presets:
            if label=='Init' and not values:
                values = [row[1] for row in self.sliders[:count]]
            assert len(values)==count, self.name
            for value,row in zip(values,self.sliders):
                assert row[2]<=value<=row[3], (self.name,label,row[0],value)
            if multiline:
                lines.append(f'ui_entry("{label}");')
                for start in range(0,len(values),4):
                    lines.append('  '+' '.join(f'ui_param({v});' for v in values[start:start+4]))
                lines.append('ui_end_entry();')
                continue
            lines.append(f'ui_entry("{label}"); '+''.join(f'ui_param({v}); ' for v in values)+'ui_end_entry();')
        return '\n'.join(lines)

    def render(self):
        body = self.stereo() if self.family else (src/self.name.lower()/'body.eel').read_text()
        values = {'voices':self.voices,'clear':self.clear,'latency':self.latency,'presets':self.bank(),'bank':self.bank(True)}
        for i,row in enumerate(self.sliders,1):
            if len(row)<5:
                continue
            values[f'range:{i}'] = ','.join(map(str,row[2:5]+row[1:2]))
            values[f'default:{i}'] = row[1]
            if isinstance(row[-1],list):
                for j,label in enumerate(row[-1]):
                    values[f'label:{i}:{j}'] = '"'+label+'"'
        for key,value in values.items():
            body = body.replace('{{'+key+'}}',str(value))
        assert '{{' not in body and body.startswith('@'), self.name
        return self.header()+body

    def arguments(self, rack=False):
        # Motion uses physical units and an external wet mix. Band processors
        # consume normalized values and handle any mix internally.
        args = []
        for i,d in self.dials().items():
            if self.family=='motion' and i==3:
                continue
            v = ('a','d','w','h1','h2')[i-1] if rack else f'v{i}'
            if rack and self.family=='motion':
                if d.log:
                    v = f'{d.lo}*({d.hi}/{d.lo})^{v}'
                else:
                    scale = 100 if d.unit=='%' else 1
                    v = f'{(d.hi-d.lo)/scale:g}*{v}{d.lo/scale:+g}'
            args.append(v)
        return args

    def call(self, rack=False):
        state = ['slot' if rack else '0']
        assert self.memory in ('state','rings','inline','none')
        if self.memory=='rings':
            state.extend(['slot+512' if rack else '16','size'])
        elif self.memory=='inline':
            state.append('size')
        elif self.memory=='none':
            state = []
        audio = ['x','y'] if rack else ['spl0','spl1']
        return self.processor+'('+','.join(state+audio+self.arguments(rack))+');'

    def adapter(self):
        unit = self.family
        return (unit+'.'+self.call(True)+'\n'+f'u={unit}.left; v={unit}.right;'
                + (' w=1;' if unit=='bands' else ''))

    def stereo(self):
        assert self.family in ('motion','bands')
        motion = self.family=='motion'
        lines = ['@init',f'memset(0,0,{self.clear});','size=ceil(0.03*srate)+4;']
        tail = f'ext_tail_size={self.tail};' if self.tail else ''
        if motion:
            lines.extend(['slew=pf_slew(0.008);','first=1;',tail,''])
        else:
            lines.extend(['slew=pf_slew(0.008); first=1;',tail,'decay=exp(-8/srate);'])
        lines.append('@block')
        dials = self.dials()
        assert len(dials)==len(self.knobs)==self.controls
        for i,d in dials.items():
            if motion:
                expr = f'slider{i}'+('*0.01' if d.unit=='%' else '')
            elif d.log:
                expr = f'log(slider{i}/{d.lo})/log({d.hi}/{d.lo})'
            else:
                expr = f'(slider{i}-({d.lo}))/{d.hi-d.lo:g}'
            lines.append(f'target{i}={expr};')
        lines.extend(['','@sample','k=first ? 1 : slew; first=0;'])
        lines.extend(f'v{i}+=k*(target{i}-v{i});' for i in dials)
        lines.append('fx.'+self.call())
        if motion:
            lines.extend(['spl0=pf_fade(spl0,fx.left,v3);','spl1=pf_fade(spl1,fx.right,v3);'])
        else:
            lines.extend(['spl0=fx.left; spl1=fx.right;',
                          'peak_l=pf_peak_hold(peak_l,spl0,decay); peak_r=pf_peak_hold(peak_r,spl1,decay);'])
        height,y = (310,217) if motion else (280,186)
        colors = ','.join(map(str,self.colors)) if motion else '0.62,0.85,1,0.12,0.35,0.55'
        lines.extend(['',f'@gfx 530 {height}',
            f'ui_begin(530,{height},"{self.name.upper()}","{self.studio[3].upper()}",{colors},{self.controls+1});',
            'ui_bank();','{{presets}}','ui_factory(530);'])
        if motion:
            plot = [f'slider{i}'+('*0.01' if d.unit=='%' else '') for i,d in dials.items() if i!=3]
            if len(plot)==2:
                plot.append('0')
            lines.extend([f'ui_motion({self.graph},0,{",".join(plot)});','ui_panel(14,155,502,120);'])
        else:
            lines.extend(['ui_panel(14,52,502,64);',f'ui_ink(); ui_text(265,72,"{self.hint}",1,1);',
                'ui_color(); ui_box(26,91,478*min(1,peak_l),5);',
                'ui_orange(); ui_box(26,100,478*min(1,peak_r),5);','ui_panel(14,125,502,118);'])
        for i,(x,label,fmt,log) in enumerate(self.knobs,1):
            lines.append(f'ui_knob({i},{x},{y},"{label}","{fmt}",{{{{range:{i}}}}},{log});')
        return '\n'.join(lines)+'\n'


sources = {}
for path in sorted(src.glob('*/module.json')):
    p = Standalone(**json.loads(path.read_text()))
    assert path.parent.name == p.name.lower() and p.name not in sources
    sources[p.name] = p

if __name__ == '__main__':
    for p in sources.values():
        if p.name in ('Charlotte','Patisserie'):
            continue  # voice.py completes these two bodies.
        path = src.parent/'Effects'/(p.name.lower()+'.jsfx')
        code = p.render()
        if '--check' in sys.argv:
            if not path.exists() or path.read_text()!=code:
                sys.exit('Stale '+str(path))
        else:
            path.write_text(code)

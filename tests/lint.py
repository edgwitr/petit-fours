"""Read every JSFX with its modules the way REAPER does and report what cannot work, without opening REAPER.

python3 tests/lint.py [name ...]

It finds calls to a function that is missing, comes later, is there twice or takes another number of values,
variables that are read but never set, a table whose name another module writes over, MIDI that is read twice in a sample, unknown sections, empty modules and parameters of an instrument that the
panel does not show, and a || b && c, which EEL2 reads as (a || b) && c. Code written by the preprocessor counts as unknown and is never reported.
"""
from pathlib import Path
import re
import sys

fx = Path(__file__).resolve().parents[1]/'Effects'
WORDS = set('function local static instance global globals loop while this _global'.split())
BUILT_IN = set('''sin cos tan asin acos atan atan2 sqr sqrt pow exp log log10 abs min max sign rand floor ceil invsqrt
memset memcpy freembuf mem_set_values mem_get_values mem_multiply_sum mem_insert_shuffle stack_push stack_pop stack_peek stack_exch
mdct imdct fft ifft fft_real ifft_real fft_permute fft_ipermute convolve_c __memtop
midisend midisend_buf midisend_str midirecv midirecv_buf midirecv_str midisyx spl slider slider_next_chg slider_automate slider_show sliderchange
file_open file_close file_rewind file_var file_mem file_avail file_riff file_text file_string file_seek
time time_precise export_buffer_to_project get_host_numchan set_host_numchan get_pin_mapping set_pin_mapping get_pinmapper_flags
set_pinmapper_flags get_host_placement strlen strcpy strcat strcmp stricmp strncmp strnicmp strncpy strncat strcpy_from strcpy_fromslider strcpy_substr
str_getchar str_setchar str_setlen str_delsub str_insert sprintf printf match matchi atomic_setifequal atomic_exch atomic_add atomic_set atomic_get
gfx_set gfx_lineto gfx_line gfx_rectto gfx_rect gfx_setpixel gfx_getpixel gfx_drawnumber gfx_drawchar gfx_drawstr gfx_measurestr
gfx_measurechar gfx_setfont gfx_getfont gfx_printf gfx_blurto gfx_blit gfx_blitext gfx_getimgdim gfx_setimgdim gfx_loadimg gfx_gradrect
gfx_muladdrect gfx_deltablit gfx_transformblit gfx_circle gfx_roundrect gfx_arc gfx_triangle gfx_getchar gfx_showmenu gfx_setcursor
gfx_getdropfile gfx_getsyscol gfx_update gfx_quit bitmap'''.split())
HOST = re.compile(r'(?:srate|num_ch|samplesblock|tempo|play_state|play_position|beat_position|ts_num|ts_denom|reg\d\d|spl\d+|slider\d+'
                  r'|trigger|gmem|mouse_\w+|gfx_\w+|ext_\w+|pdc_\w+|midi_bus|bypassed|recorded)$')
NAME = re.compile(r'(?<![\w.$#])[A-Za-z_][\w.]*')
SETS = re.compile(r'\s*(?:=(?!=)|[-+*/%^|&]=)')
UNKNOWN = '__written__'


def clean(text):
    """Drop comments and what stands inside strings, but keep the lines."""
    pattern = r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/|\'(?:\\.|[^\'\\])*\''
    return re.sub(pattern, lambda m: ('""' if m[0][0] == '"' else '0' if m[0][0] == "'" else ' ')+'\n'*m[0].count('\n'),
                  text, flags=re.S)


class Product:
    def __init__(self, path):
        self.path, self.wrong = path, []
        self.written = set()  # Names that the preprocessor may write.
        self.pieces = []      # (section, module, line, text) in the order that REAPER compiles.
        self.seen = set()
        self.read(path)
        order = ['init', 'slider', 'block', 'sample', 'serialize', 'gfx']
        self.pieces.sort(key=lambda piece: order.index(piece[0]))

    def spread(self, path):
        """Put included text in its place and a mark where the preprocessor writes code."""
        text = path.read_text()
        assert text.strip(), f'{path.name} is empty'

        def block(match):
            code = re.sub(r'//[^\n]*', '', match[1])
            self.written.update(re.findall(r'[A-Za-z_]\w*', code))
            parts = [self.recipe(fx/name) if name.startswith('recipe') else self.spread(fx/name)
                     for name in re.findall(r'include\("([^"]+)"\)', code)]
            rest = re.sub(r'include\("[^"]+"\);?', '', code).strip()
            return '\n'.join(parts)+(f' {UNKNOWN} ' if rest else '')
        return re.sub(r'<\?(.*?)\?>', block, text, flags=re.S)

    def recipe(self, path):
        """A recipe emits its text under conditions, so only its names are known."""
        text = path.read_text()
        self.written.update(name.lower() for name in re.findall(r'[A-Za-z_]\w*', text))
        for name in re.findall(r'include\("([^"]+)"\)', text):
            self.recipe(fx/name)
        return f' {UNKNOWN} '

    def read(self, path):
        text = self.spread(path)
        head = re.split(r'^@', text, maxsplit=1, flags=re.M)[0]
        for name in re.findall(r'^\s*import\s+(\S+)', text, re.M):
            if name not in self.seen:
                self.seen.add(name)
                self.read(fx/name)
        for match in re.finditer(r'^@(\w+)[^\n]*\n(.*?)(?=^@\w|\Z)', text, re.M | re.S):
            self.pieces.append((match[1], path.name, clean(match[2])))
        self.wrong += [f'{path.name}: REAPER knows no section {line}' for line in re.findall(r'^@.*', text, re.M)
                       if not re.fullmatch(r'@(init|slider|block|sample|serialize|gfx( +\d+ +\d+)?)\s*', line)]
        self.written.update(re.findall(r'^slider\d+:(\w+)=', head, re.M))
        if self.written & {'smooth_sliders', 'smooth_targets'}:
            self.written.update(f'v{i}' for i in range(1, 65))

    def closing(self, text, start):
        depth = 0
        for match in re.compile(r'[()]').finditer(text, start):
            depth += 1 if match[0] == '(' else -1
            if not depth:
                return match.start()
        self.wrong.append('unbalanced ( near '+text[start:start+50].strip())
        return len(text)

    def values(self, text, start):
        """The values in a call, or None where the preprocessor may add some."""
        end = self.closing(text, start)
        inside = text[start+1:end]
        if UNKNOWN in inside:
            return None
        parts, depth, last = [], 0, 0
        for i, char in enumerate(inside):
            depth += (char in '([')-(char in ')]')
            if char == ',' and not depth:
                parts.append(inside[last:i])
                last = i+1
        parts.append(inside[last:])
        return parts if inside.strip() else []

    def reads(self, name, bodies, chain=()):
        """How many places reached from a section or a function step on in the MIDI of the block."""
        if name == 'pf_midi_events':
            return 1
        if name in chain:
            return 0
        return sum(self.reads(call.lower(), bodies, (*chain, name)) for call in re.findall(r'([A-Za-z_][\w.]*)\s*\(', bodies.get(name, '')))

    def check(self):
        known, assigned, reads, bodies = {}, set(self.written), {}, {}
        tables, setters = {}, {}  # Who reserves memory under a name and who else writes that name.

        def scan(text, module, own):
            for match in NAME.finditer(text):
                name, after = match[0].lower(), match.end()
                if name in WORDS or name == UNKNOWN:
                    continue
                tail = name.split('.')[-1]
                if re.match(r'\s*\(', text[after:after+40]):
                    parts = self.values(text, text.index('(', after))
                    if name in BUILT_IN:
                        # Some of these answer through their values.
                        assigned.update(p.strip().lower() for p in parts or [] if re.fullmatch(r'\s*[A-Za-z_][\w.]*\s*', p)
                                        and name in OUTPUT)
                    elif tail not in known:
                        if tail not in self.written and not any(tail.startswith(w) for w in made):
                            self.wrong.append(f'{module}: {name}() is missing or defined later')
                    elif parts is not None and len(parts) not in known[tail]:
                        self.wrong.append(f'{module}: {name}() takes {" or ".join(map(str, sorted(known[tail])))} values, not {len(parts)}')
                elif SETS.match(text, after):
                    assigned.add(tail)
                    if tail not in own:
                        table = re.match(r'\s*=\s*pf_reserve\b', text[after:after+40])
                        (tables if table else setters).setdefault(tail, set()).add(module)
                elif tail not in own and not HOST.match(tail):
                    reads.setdefault(tail, module)

        made = {'pf_box_', 'pf_'} if 'rack-catalog.jsfx-inc' in self.seen else set()
        for section, module, text in self.pieces:
            for opened, closed in ('()', '[]'):
                if text.count(opened) != text.count(closed):
                    self.wrong.append(f'{module}: @{section} has {text.count(opened)} {opened} and {text.count(closed)} {closed}')
            self.wrong += [f'{module}: {part} counts as rand(1)' for part in re.findall(r'\brand\(0?\.\d+\)', text)]
            self.wrong += [f'{module}: a minus is squared away near {part}' for part in squared(text)]
            self.wrong += [f'{module}: && after || without parentheses near {part}' for part in mixed(text)]
            at = last = 0
            bare = []
            for match in re.finditer(r'\bfunction\s+([\w.]+)\s*(?=\()', text):
                if match.start() < at:
                    continue
                scan(text[at:match.start()], module, set())
                name = match[1].lower()
                end = self.closing(text, match.end())
                params = re.findall(r'[\w.#*]+', text[match.end()+1:end])
                own = {p.lower().rstrip('*') for p in params}
                end += 1
                while True:
                    extra = re.compile(r'\s*(local|static|instance|globals?)\s*(?=\()').match(text, end)
                    if not extra:
                        break
                    close = self.closing(text, extra.end())
                    names = {p.lower() for p in re.findall(r'[\w.#]+', text[extra.end()+1:close])}
                    if not extra[1].startswith('global'):
                        own |= names
                    end = close+1
                start = text.index('(', end)
                at = self.closing(text, start)+1
                scan(text[start:at], module, own)
                bodies[name] = text[start:at]
                bare.append(text[last:match.start()])
                last = at
                if len(params) in known.setdefault(name, set()):
                    self.wrong.append(f'{module}: {name}() is defined twice')
                known[name].add(len(params))
            scan(text[at:], module, set())
            bodies[section] = bodies.get(section, '')+' '.join([*bare, text[last:]])
        turns = self.reads('sample', bodies)
        if turns > 1:
            self.wrong.append(f'@sample reads MIDI {turns} times, so an event may come before the host is ready for it')
        self.wrong += [f'{module}: {name} is a table of {owner}' for name, owners in tables.items() for owner in owners
                       for module in setters.get(name, set())-owners]
        self.wrong += [f'{module}: {name} is read but never set' for name, module in reads.items() if name not in assigned]
        return self


OUTPUT = {'midirecv', 'file_var', 'file_riff', 'gfx_measurestr', 'gfx_measurechar', 'gfx_getimgdim', 'gfx_getpixel', 'match', 'matchi',
          'mem_get_values', 'stack_pop', 'stack_exch', 'get_host_placement', 'atomic_get', 'midirecv_buf', 'file_string', 'memset'}


def mixed(text):
    """Places where && follows || without parentheses. Both weigh the same in EEL2."""
    either, found = [False], []
    for match in re.finditer(r'\|\||&&|[()\[\];,?:]|(?<![=!<>])=(?!=)', text):
        mark = match[0]
        if mark in '([':
            either.append(False)
        elif mark in ')]':
            either = either[:-1] or [False]
        elif mark == '||':
            either[-1] = True
        elif mark != '&&':
            either[-1] = False
        elif either[-1]:
            found.append(' '.join(text[max(0, match.start()-30):match.end()+20].split()))
    return found


def squared(text):
    """Places like -(x)^2, which EEL2 reads as (-x)^2."""
    found = []
    for match in re.finditer(r'(?<=[(,=?:;*/+])\s*-(?=\()', text):
        at, deep = match.end(), 0
        while at < len(text):
            deep += (text[at] == '(')-(text[at] == ')')
            at += 1
            if not deep:
                break
        if text[at:at+1] == '^':
            found.append(' '.join(text[match.start():at+8].split()))
    return found


def hidden(path):
    """Parameters of an instrument without a knob or a button."""
    source = path.read_text()
    shown = source.split('@gfx', 1)[1]
    for module in re.findall(r'include\("([^"]+)"\)', shown):
        shown += (fx/module).read_text()
    return [label for number, label in re.findall(r'^control\((\d+),"([^"]*)"', source, re.M)
            if not re.search(rf'\b(?:dial|knob|ui_choice)\({number},', shown)]


if __name__ == '__main__':
    paths = [fx/f'{name}.jsfx' for name in sys.argv[1:]] or sorted(fx.glob('*.jsfx'))
    count = 0
    for path in paths:
        wrong = Product(path).check().wrong
        if path.name.startswith('bonbon-'):
            wrong += [f'{label} is not on the panel' for label in hidden(path)]
        for line in dict.fromkeys(wrong):
            print(f'{path.name}: {line}')
            count += 1
    assert not count, f'{count} mistakes'
    print(f'{len(paths)} JSFX read, no broken calls, unset variables or hidden parameters')

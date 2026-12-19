"""Toolbar, automation and transport decorations for the Default 7 layouts."""
import re
import zlib
from struct import unpack_from
from confections import chunk, PINK, render, COCOA, BISCUIT, Sprite, mix


def stroke(c, ink, *points, width=1.8):
    for a,b in zip(points,points[1:]):
        c.line(*a,*b,width,ink)


def glaze(c,w,h,r,face):
    c.box(0,0,w,h,r,COCOA)
    c.box(0,-.5,w-2,h-3,r-1,mix(face,BISCUIT,.55))
    c.box(0,.2,w-3,h-4.5,r-1.5,face)


def icing(c,ink):
    c.dot(0,-4,1.8,ink)
    c.box(0,2,3,7,1.5,ink)
    c.box(0,5,6,2,1,ink)


def curve(c,ink,jam):
    points = [(-6,3),(0,-3),(6,1)]
    stroke(c,ink,*points)
    for x,y in points:
        c.dot(x,y,2,ink)
        c.dot(x,y,1.2,jam)


def tool(c,key,ink,face,jam):
    name = key.split('_')[1]
    def pen(*points):
        stroke(c,ink,*points)
    if name == 'projprop':
        c.dot(0,0,9,ink)
        c.dot(0,0,7,face)
        icing(c,ink)
    elif name in ('undo','redo'):
        d = 1 if name=='undo' else -1
        pen((-3*d,-8),(-8*d,-3),(-3*d,2))
        pen((-7*d,-3),(4*d,-3),(7*d,0),(7*d,4),(4*d,7),(-2*d,7))
    elif name == 'new':
        c.box(0,0,14,18,3,ink)
        c.box(0,0,10,14,2,face)
        pen((-3,0),(3,0))
        pen((0,-3),(0,3))
    elif name == 'load':
        pen((-8,5),(-8,-6),(-2,-6),(0,-4),(7,-4),(7,-2))
        pen((-8,6),(-5,-1),(9,-1),(6,6),(-8,6))
    elif name == 'save':
        c.box(0,0,17,17,3,ink)
        c.box(0,-5,9,4,1,face)
        c.box(0,4,11,6,1,face)
        c.dot(2,-5,1,ink)
    elif name == 'lock':
        x = 0 if key.endswith('on') else 4
        pen((-4,0),(-4,-5),(-2,-8),(2,-8),(4,-5),(4,-1-x*.6))
        c.box(0,4,15,10,3,ink)
        c.dot(0,4,2,face)
    elif name == 'metro':
        pen((-7,7),(-2,-8),(2,-8),(7,7),(-7,7))
        pen((0,4),(7,-6))
        c.dot(6,-5,2,jam)
    elif name == 'razor':
        pen((-8,-7),(3,-7),(8,-2),(-2,8),(-8,-7))
        pen((-5,-4),(0,5))
        c.dot(2,-2,1.6,ink)
    elif name == 'marquee':
        for i in range(-6,7,4):
            for side in (-7,7):
                c.dot(i,side,1.1,ink)
                c.dot(side,i,1.1,ink)
        c.box(0,0,10,10,2,mix(face,ink,.25))
    elif name == 'grid':
        for i in (-6,0,6):
            pen((i,-8),(i,8))
            pen((-8,i),(8,i))
    elif name == 'xfade':
        pen((-8,-6),(-4,-6),(4,6),(8,6))
        pen((-8,6),(-4,6),(4,-6),(8,-6))
    elif name == 'group':
        for x,y in [(-4,3),(4,-3)]:
            c.box(x,y,11,9,4,ink)
            c.box(x,y,7,5,2,face)
        pen((-4,3),(4,-3))
    elif name == 'ripple':
        for i,y in enumerate((-5,0,5)):
            c.box(-6,y,5,3,1,ink)
            shift = key.endswith('all') or (i==1 and key.endswith('one'))
            c.box(6 if shift else 2,y,6,3,1,ink)
    elif name == 'envitem':
        c.box(0,0,20,15,4,ink)
        c.box(0,0,17,12,3,face)
        curve(c,ink,jam)
    elif name in ('snap','relsnap'):
        c.box(0,0,16,17,7,ink)
        c.box(0,-3,9,16,4,face)
        c.box(0,-6,16,2,0,face)
        if name=='relsnap':
            c.dot(0,-3,2,jam)


# Small fixed sprite captions, independent of the user's font selection.
LETTERS = dict(A='0e11111f111111',B='1e11111e11111e',C='0f10101010100f',
    D='1e11111111111e',E='1f10101e10101f',F='1f10101e101010',H='1111111f111111',
    I='0e04040404040e',L='1010101010101f',M='111b1515111111',N='11191513111111',O='0e11111111110e',
    P='1e11111e101010',R='1e11111e141211',S='0f10100e01011e',T='1f040404040404',
    U='1111111111110e',V='111111110a0a04',W='1111111515150a',Y='11110a04040404')


def caption(c,text,y,ink,step=1):
    for i,letter in enumerate(text):
        for j,row in enumerate(bytes.fromhex(LETTERS[letter])):
            for k in range(5):
                if row & (16>>k):
                    c.dot(((i-len(text)/2)*6+k+1)*step,y+(j-3)*step,.69*step,ink)


def automation(c,key,p,face):
    mode = key.removesuffix('_ol').split('_')[-1]
    accent = dict(read='mint',touch='apricot',touched='berry',write='berry',
                  latch='lavender',latched='berry',preview='sky',bypass='berry').get(mode)
    label = dict(env='TRIM',preview='PREV',latched='LATCH',touched='TOUCH').get(mode,mode.upper())
    ink = p['base'] if accent else p['ink']
    if accent:
        face = mix(p[accent],face,.1)
    if key.startswith('global'):
        glaze(c,56,34,10,face)
        c.y -= 6
        curve(c,ink,p['berry'])
        caption(c,label,12,ink,1.25)
    elif key.startswith('mcp'):
        glaze(c,20,19,8,face)
        curve(c,ink,p['berry'])
        caption(c,label,16,p['ink'],.68)
    elif key.startswith('tcp'):
        caption(c,label,0,p[accent or 'ink'],1.4)
    else:
        glaze(c,39,19,8,face)
        caption(c,label,0,ink,1.1)


def tempo(c,key,p,face):
    ink = p['ink']
    if 'timebase' in key:
        c.box(0,0,15,34,6,face)
        if key.endswith('time'):
            c.dot(0,0,6,ink)
            c.dot(0,0,4.5,face)
            stroke(c,ink,(0,-3),(0,0),(2,1))
            return
    else:
        c.box(0,0,59,20,7,face)
        if key=='transport_tap':
            return
        for y in (-1,2):
            c.box(5,y,8,1.6,.8,ink)
        c.x -= 7
    c.dot(-1,4,2.8,ink)
    if 'half' in key:
        c.dot(-1,4,1.3,face)
    c.line(1,4,1,-6,1.6,ink)
    if 'eighth' in key:
        stroke(c,ink,(1,-6),(4,-3),(4,-1))
    if 'dotted' in key:
        c.dot(4,4,1,ink)


def scrollbar(data,w,h,p):
    # Default 7 stores the scroll and zoom states together as unfiltered RGBA.
    # Keep native stretch markers, transparency and the layout of every state.
    compressed = bytearray()
    pos = 8
    while pos < len(data):
        size,tag = unpack_from('>I4s',data,pos)
        if tag==b'IDAT':
            compressed.extend(data[pos+8:pos+8+size])
        pos += size+12
    raw = bytearray(zlib.decompress(compressed))
    stride = 1+4*w
    if data[24:29]!=bytes((8,6,0,0,0)) or len(raw)!=stride*h or any(raw[::stride]):
        raise ValueError('Unsupported Default 7 scrollbar format')
    caramel = mix(p['apricot'],p['panel'],.32)
    def shade(pixel):
        r,g,b,a = pixel
        if not a or pixel==PINK or pixel==b'\xff\xff\x00\xff':
            return pixel
        if (r,g,b) in ((51,51,51),(171,177,177),(48,66,71)):
            color = p['panel']
        elif (r,g,b) in ((89,89,89),(0,0,0)):
            color,a = caramel,255
        elif (r,g,b) in ((106,106,106),(141,141,141)):
            color,a = p['apricot'],255
        elif g-r>30:
            color = p['mint'] if r<100 else p['paper']
        else:
            color = mix(p['ink'],p['base'],max(0,1-abs(r-51)/80))
        return color+bytes([a])
    colors = {}
    for y in range(h):
        for j in range(y*stride+1,(y+1)*stride,4):
            pixel = bytes(raw[j:j+4])
            if pixel not in colors:
                colors[pixel] = shade(pixel)
            raw[j:j+4] = colors[pixel]
    return data[:33]+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')


def decorate(path,data,p,light):
    folder,_,file = path.rpartition('/')
    s = {'':1,'150':1.5,'200':2}.get(folder)
    if not s:
        return data
    key = file[:-4]
    w,h = unpack_from('>II',data,16)
    if key == 'mcp_extmixbg':
        c = Sprite(w,h,s)
        c.box(w/2,h/2,w,h,0,p['paper'])
        return c.png()
    if light and key in ('scrollbar','scrollbar_3','midi_inline_scrollbar'):
        return scrollbar(data,w,h,p)
    if light and key.startswith(('meter_bg_','meter_strip_','meter_clip_')):
        c = Sprite(w,h,s)
        if key.startswith('meter_clip_'):
            c.box(w/2,h/2,w,h,0,p['panel'])
            if key=='meter_clip_h':
                c.box(w*.75,h/2,w/2,h,0,p['berry'])
            else:
                c.box(w/2,h*.75,w,h/2,0,p['frost' if key.endswith('rms2') else 'berry'])
        elif key.startswith('meter_bg_'):
            c.box(w/2,h/2,w,h,0,p['alternate'])
        else:
            # Four pixels per state, in unlit/lit pairs. Gain reduction has one pair.
            vertical = key.startswith('meter_strip_v')
            colors = [p['alternate'],p['mint'],p['panel'],p['mint'],
                      mix(p['paper'],p['apricot'],.16),p['apricot'],
                      mix(p['paper'],p['berry'],.16),p['berry']]
            if key.endswith('_gr'):
                colors = [p['alternate'],p['apricot']]
            elif key.endswith('_rms'):
                colors[1] = p['pistachio']
            if (w,h) != ((4*len(colors),2) if vertical else (2,4*len(colors))):
                raise ValueError('Unexpected meter dimensions: '+path)
            for i,color in enumerate(colors):
                x = 4*i+2
                if vertical:
                    c.box(x,1,4,2,0,color)
                else:
                    c.box(1,x,2,4,0,color)
        return c.png()
    if light and key in ('tcp_labelBlock_bg','tcp_labelBlock_bg_sel','mcp_volbg'):
        c = Sprite(w,h,s)
        c.x,c.y = w/(2*s),h/(2*s)
        if key=='mcp_volbg':
            for i in range(int(11*s+.5)+1):
                c.guides.update(((i,0),(w-1-i,h-1)))
            for i in range(int(9*s+.5)+1):
                c.guides.update(((0,i),(w-1,h-1-i)))
            c.box(0,0,24,20,0,p['paper'])
            c.box(0,0,2,19,1,p['line'])
        else:
            # The name capsule overhangs the control by two logical pixels.
            for i in range(int(2*s)+1):
                c.yellow.update(((0,i),(w-1,h-1-i),(w-1-i,h-1)))
            c.guides.update((i,0) for i in range(1,int(12*s)+1))
            c.guides.update((w-1-i,h-1) for i in range(int(2*s)+1,int(12*s)+1))
            for i in range(int(2*s)+1,int(3*s)+1):
                c.guides.update(((0,i),(w-1,h-1-i)))
            c.box(0,0,34,24,12,p['line'])
            c.box(0,0,32,22,11,p['selected' if key.endswith('_sel') else 'paper'])
        return c.png()
    if key=='transport_knob_bg_small':
        c = Sprite(w,h,s)
        c.yellow.update(((0,0),(w-1,h-1)))
        for i in range(1,int(s)+1):
            c.guides.update(((i,0),(0,i),(w-1-i,h-1),(w-1,h-1-i)))
        c.x,c.y = w/(2*s),h/(2*s)
        glaze(c,33,33,16.5,p['panel'])
        c.dot(0,0,12,p['line'])
        c.dot(0,0,10,COCOA)
        return c.png()
    if key in ('transSectionBg','tcp_infoblock_bg'):
        c = Sprite(w,h,s)
        n = int(10*s)+1 if key=='transSectionBg' else 3
        for i in range(n):
            c.guides.update(((i,0),(0,i),(w-i-1,h-1)))
            if key!='transSectionBg' or i<=int(9*s):
                c.guides.add((w-1,h-i-1))
        c.x,c.y = w/(2*s),h/(2*s)
        c.box(0,0,(w-2)/s,(h-2)/s,8,p['line'])
        c.box(0,0,(w-2)/s-2,(h-2)/s-2,7,p['paper'])
        return c.png()
    if re.fullmatch('toolbar_(new|load|save|projprop|undo|redo|ripple_(all|one|off)|'
                    '(razor|marquee_cursor_selection|metro|grid|lock|xfade|group|snap|relsnap|envitem)_(on|off))',key):
        kind = 'tool'
    elif re.fullmatch('mcp_(mono|stereo|io(_s)?(_r)?(_dis)?)_ol',key):
        kind = 'mixer'
    elif key=='mixer_menu_ol':
        kind = 'info'
    elif re.fullmatch('(track|mcp)_env(_[a-z]+)?_ol|global_[a-z]+|tcp_infoblock_env(_[a-z]+)*',key):
        kind = 'auto'
    elif key.startswith(('transport_basis_','transport_timebase_')) or key=='transport_tap':
        kind = 'tempo'
    else:
        return render(path,data,p)
    c = Sprite(w,h,s)
    border = int(key.endswith('_ol'))
    if key.startswith('mcp'):
        for i in range(int(s)+1):
            c.guides.update(((i,0),(w-1-i,h-1)))
    elif border:
        c.guides.add((0,0))
        c.guides.update((w-1,h-1-i) for i in range(int(2*s)+1))
    count = 1 if key.startswith('tcp') else 3
    width = (w-2*border)/count
    for i in range(count):
        c.x = (border+(i+.5)*width)/s
        c.y = 10+border/s if border else h/(2*s)
        c.y += (0,-.35,.45)[i] if kind!='tempo' else 0
        active = key.endswith(('_on','_one','_all'))
        face = mix(p['mint' if active else 'panel'],(p['paper'],BISCUIT,COCOA)[i],(.08,.22,.17)[i])
        if kind=='tool':
            glaze(c,28,28,9,face)
            tool(c,key,p['base' if active else 'ink'],face,p['berry'])
        elif kind=='mixer':
            glaze(c,20,19,7,face)
            if key.startswith('mcp_io'):
                # Master send, sends and receives in REAPER's usual order.
                for x,enabled,role in [(-5,'_dis' not in key,'mint'),(0,'_s' in key,'apricot'),(5,'_r' in key,'sky')]:
                    c.box(x,0,3.6,11,1.8,p[role if enabled else 'line'])
                label = 'ROUTE'
            else:
                mono = key.startswith('mcp_mono')
                for x in (-3,3):
                    c.dot(x,0,4.5,p['berry' if mono else 'ink'])
                    if not mono:
                        c.dot(x,0,3,face)
                label = 'MONO'
            caption(c,label,16,p['ink'],.7)
        elif kind=='info':
            glaze(c,19,19,9,face)
            icing(c,p['ink'])
        elif kind=='auto':
            automation(c,key,p,face)
        else:
            tempo(c,key,p,face)
    return c.png()

"""Draw REAPER 7 controls in logical pixels, with 3x coverage sampling."""
from math import ceil, cos, pi, sin, sqrt
from struct import pack, unpack_from
import re
import zlib

COCOA = bytes.fromhex('43222a')
CREAM = bytes.fromhex('fff4df')
CRUST = bytes.fromhex('ac5936')
BISCUIT = bytes.fromhex('ffca7f')
PINK = b'\xff\0\xff\xff'


def mix(a, b, t):
    return bytes(round(x+(y-x)*t) for x,y in zip(a,b))


def chunk(tag, data):
    return pack('>I', len(data))+tag+data+pack('>I', zlib.crc32(tag+data))


class Sprite:
    def __init__(self, w, h, scale):
        self.w, self.h, self.s = w, h, scale*3
        self.rows = [[None]*(3*w) for _ in range(3*h)]
        self.x = self.y = 0
        self.guides = set()
        self.yellow = set()

    def box(self, x, y, w, h, radius, color):
        x, y = (self.x+x)*self.s, (self.y+y)*self.s
        w, h, r = w*self.s, h*self.s, radius*self.s
        for j in range(ceil(y-h/2-.5), ceil(y+h/2-.5)):
            dy = max(0, abs(j+.5-y)-h/2+r)
            dx = w/2-r+sqrt(max(0,r*r-dy*dy))
            left, right = ceil(x-dx-.5), ceil(x+dx-.5)
            self.rows[j][left:right] = [color]*(right-left)

    def dot(self, x, y, r, color):
        self.box(x,y,2*r,2*r,r,color)

    def line(self, x, y, u, v, width, color):
        steps = ceil(max(abs(x-u),abs(y-v))*3)
        for i in range(steps+1):
            self.dot(x+(u-x)*i/steps,y+(v-y)*i/steps,width/2,color)

    def png(self):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            strip = self.rows[3*y:3*y+3]
            for x in range(self.w):
                if (x,y) in self.yellow:
                    raw.extend(b'\xff\xff\x00\xff')
                    continue
                if (x,y) in self.guides:
                    raw.extend(PINK)
                    continue
                pixels = [p for row in strip for p in row[3*x:3*x+3] if p]
                if pixels:
                    raw.extend(bytes(round(sum(c)/len(pixels)) for c in zip(*pixels)))
                    raw.append(round(len(pixels)*255/9))
                else:
                    raw.extend(bytes(4))
        return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>IIBBBBB',self.w,self.h,8,6,0,0,0))
                +chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))


def tile(c, key, p, face):
    label = key.split('_')[1]
    color = {'mute_on':'berry','solo_on':'apricot','fx_norm':'mint','fx_dis':'berry'}.get(key.split('_',1)[1])
    ink = p['panel'] if color else p['ink']
    if color:
        face = mix(p[color],face,.15)
    c.box(0,0,19,19,4,COCOA)
    c.box(0,-.6,17.5,16.6,3,mix(face,BISCUIT,.6))
    c.box(0,0,16.5,15.7,3,face)
    c.box(0,0,14,13,2,mix(face,COCOA,.35))
    c.box(0,.3,12.7,11.7,1.6,face)
    strokes = {
        'mute': [[(-4,4),(-4,-4),(0,1),(4,-4),(4,4)]],
        'solo': [[(3,-4),(-2,-4),(-3.5,-2.5),(-3,-1),(3,1),(3.5,2.5),(2,4),(-3,4)]],
        'fx': [[(-1,-4),(-5,-4),(-5,4)],[(-5,0),(-2,0)],[(1,-4),(5,4)],[(1,4),(5,-4)]],
    }
    for path in strokes[label]:
        for a,b in zip(path,path[1:]):
            c.line(*a,*b,1.7 if label=='fx' else 2,ink)
    if key.endswith('_dis'):
        c.line(-6,5,6,-5,1.5,ink)


def bonbon(c, key, p, face):
    # Compact chocolate drops for the 14–20 pixel secondary buttons.
    monitor = '_monitor_' in key
    if 'fxon' in key or key.endswith(('bypass_off','monitor_on')):
        accent = 'mint'
    elif 'fxoff' in key or key.endswith(('bypass_on','_inv')):
        accent = 'berry'
    elif key.endswith('_auto'):
        accent = 'apricot'
    else:
        accent = None
    ink = p['base'] if accent else p['ink']
    fill = mix(p[accent],face,.12) if accent else face
    r = 6.8 if key.startswith(('track_monitor','envcp')) else 7.4
    c.dot(0,0,r,COCOA)
    c.dot(0,-.4,r-.8,mix(fill,BISCUIT,.65))
    c.dot(0,.2,r-1.4,fill)
    if monitor:
        c.box(-2,0,3,4,.5,ink)
        for i in range(7):
            c.box(-2+i*.4,0,.6,4+i*.55,0,ink)
        if key.endswith('_on'):
            for i in range(-6,7):
                c.dot(3.7*cos(i/7),3.7*sin(i/7),.7,ink)
        elif key.endswith('_auto'):
            c.line(2,2,3,-2,1,ink)
            c.line(3,-2,4,2,1,ink)
            c.line(2.5,1,3.5,1,1,ink)
    elif '_phase_' in key:
        c.dot(0,0,4.3,ink)
        c.dot(0,0,2.9,fill)
        c.line(-3.6,3.6,3.6,-3.6,1.5,ink)
    else:
        for i in range(31):
            angle = (i-15)*pi/20
            c.dot(3.7*sin(angle),3.7*cos(angle),.85,ink)
        c.line(0,-4.5,0,-.3,1.8,ink)


def cherry(c, key, p, face):
    active = key.endswith('_on')
    c.line(-1,-3,2,-8,2,COCOA)
    c.box(4,-7,6,3,1.5,p['pistachio'])
    c.dot(0,1,8.2,COCOA)
    c.dot(0,1,7.2,CREAM if active else p['soft'])
    c.dot(0,1,6.2,mix(bytes.fromhex('e51d43'),face,.15) if active else face)
    ink = CREAM if active else p['ink']
    if 'auto' in key:
        c.line(-3,4,0,-2,1.6,ink)
        c.line(0,-2,3,4,1.6,ink)
        c.line(-2,2,2,2,1.4,ink)
    else:
        c.dot(-2,-1.5,1.5,ink)
    if 'norec' in key:
        c.line(-6,7,6,-5,3,COCOA)
        c.line(-6,7,6,-5,1.5,BISCUIT)


def cookie(c, key, p, face):
    action = key.split('_')[1]
    for i in range(12):
        a = i*pi/6
        x,y = 10*cos(a),10*sin(a)
        c.dot(x,y+.6,3.5,CRUST)
        c.dot(x,y-.3,3.1,BISCUIT)
    c.dot(0,0,11,CRUST)
    active = key.endswith('_on')
    accent = {'pause':'apricot','record':'berry'}.get(action,'mint')
    c.dot(0,0,10,mix(p[accent],face,.15) if active else face)
    ink = p['base'] if active else p['ink']
    if action == 'record':
        c.dot(0,0,6,ink if active else p['berry'])
    elif action == 'stop':
        c.box(0,0,10,10,1,ink)
    elif action == 'pause':
        for x in (-3,3):
            c.box(x,0,3.5,11,.6,ink)
    elif action == 'repeat':
        for d in (-1,1):
            c.line(-5*d,-3*d,5*d,-3*d,2,ink)
            c.line(2*d,-6*d,5*d,-3*d,2,ink)
            c.line(-5*d,-3*d,-5*d,0,2,ink)
    elif action in ('previous', 'next'):
        d = -1 if action == 'previous' else 1
        for x in (-3, 2):
            for y in (-4, 4):
                c.line((x-2)*d,y,(x+2)*d,0,2,ink)
    else:
        d = -1 if action == 'home' else 1
        if action != 'play':
            c.box(5*d,0,2,11,.5,ink)
        for i in range(20):
            c.box(d*(i*.45-4),0,.55,11-i*.54,0,ink)


def knob(c, key, p):
    for i in range(25):
        c.x, c.y = 10, 10+i*20
        c.dot(0,0,10,COCOA)
        c.dot(0,0,9.2,BISCUIT)
        for j in range(10):
            c.dot(7.5*sin(j*pi/5),7.5*cos(j*pi/5),.65,CRUST)
        c.dot(0,0,6,COCOA)
        c.dot(0,0,5,p[key.split('_')[1]])
        a = (i-12)*pi/16
        c.line(2*sin(a),-2*cos(a),8*sin(a),-8*cos(a),3,COCOA)
        c.line(2*sin(a),-2*cos(a),8*sin(a),-8*cos(a),1.5,CREAM)


def macaron(c, vertical, p, scale):
    c.x,c.y = (c.w-1)/(2*scale),(c.h-1)/(2*scale)
    if vertical:
        margin = {1:5,1.5:8,2:9}[scale]
        for i in range(margin):
            c.guides.update([(c.w-1,i),(c.w-1,c.h-1-i)])
    else:
        c.guides.update([(0,c.h-1),(c.w-1,c.h-1)])
    def layer(x,y,w,h,r,color):
        c.box(*( (x,y,w,h) if vertical else (y,x,h,w) ),r,color)
    height = 34 if vertical else 22
    layer(0,0,22,height,9,COCOA)
    for d in (-1,1):
        length = height/2-2
        layer(0,d*(length/2+1),20,length,min(7,length/2),p['berry'])
        layer(0,d*3,20,2,1,mix(p['berry'],CREAM,.4))
    layer(-3,4-height/2,6,1.6,.8,CREAM)
    layer(0,0,19,3,1,CREAM)
    layer(0,0,21,1,0,COCOA)


def dialog_slider(w,h,scale,key,p):
    # Preserve Default 7's stretch guides and the thumb's centre line.
    c = Sprite(w,h,scale)
    c.x,c.y = w/(2*scale),h/(2*scale)
    accent = p['mint' if key.startswith('gen_pan') else 'berry']
    if 'thumb' in key:
        c.y -= .5/scale
        c.guides.update([(0,h-1),(w-1,h-1)])
        c.dot(0,0,8,COCOA)
        c.dot(0,0,7,BISCUIT)
        c.dot(0,0,6,accent)
        c.box(0,0,2,12,1,CREAM)
        c.dot(-3,-3,1,CREAM)
    else:
        for i in range(int(10*scale)+1):
            c.guides.update([(i,0),(w-1-i,h-1)])
        for i in range(int(scale)+1):
            c.guides.update([(0,i),(w-1,h-1-i)])
        c.box(0,0,21,8,4,p['line'])
        c.box(0,0,19,6,3,p['alternate'])
        c.box(0,0,17,2,1,mix(accent,p['line'],.55))
    return c.png()


def render(path, data, roles):
    scale = {'':1,'150':1.5,'200':2}.get(path.rpartition('/')[0])
    key = path.split('/')[-1][:-4]
    if not scale or not path.endswith('.png'):
        return data
    w,h = unpack_from('>II',data,16)
    if re.fullmatch(r'gen_(vol|pan)(thumb|bg)_horz',key):
        return dialog_slider(w,h,scale,key,roles)
    if key in ('tcp_volthumb','mcp_volthumb'):
        sizes = {'tcp_volthumb': [(29,29),(43,43),(56,57)],
                 'mcp_volthumb': [(24,53),(36,80),(47,104)]}
        if (w,h) != sizes[key][(1,1.5,2).index(scale)]:
            raise ValueError('Unexpected fader size: '+path)
        c = Sprite(w,h,scale)
        macaron(c,key.startswith('mcp'),roles,scale)
        return c.png()
    if key in ('tcp_pan_knob_stack','tcp_vol_knob_stack','tcp_wid_knob_stack'):
        c = Sprite(w,h,scale)
        if (w,h) != (20*scale,500*scale):
            raise ValueError('Unexpected knob size: '+path)
        knob(c,key,dict(pan=roles['berry'],vol=roles['mint'],wid=roles['lavender']))
        return c.png()
    if re.fullmatch(r'track_(mute|solo)_(on|off)|(?:track|mcp)_fx_(norm|empty|dis)',key):
        draw = tile
    elif re.fullmatch(r'track_fx(on|off|empty)_(h_ol|v_ol)|envcp_bypass_(on|off)|'
                      r'(track|mcp)_monitor_(on|off|auto)|track_phase_(inv|norm)|'
                      r'mcp_phase_(norm_ol|inv)|gen_phase_(norm|inv)',key):
        draw = bonbon
    elif re.fullmatch('track_recarm_(auto_|)(on|off|auto|norec)_ol',key):
        draw = cherry
    elif re.fullmatch('transport_((play|record)_(ol|on)|pause(_on)?|repeat_(on|off)|stop|home|end|next|previous)',key):
        draw = cookie
    elif key in ('track_mute_off_ol','track_solo_off_ol','track_fx_norm_ol','track_fx_empty_ol','track_fx_dis_ol'):
        draw = None  # Relief is baked into the new button face.
    else:
        return data
    c = Sprite(w,h,scale)
    border = int(key.endswith('_ol'))
    if draw == bonbon:
        if key.startswith(('envcp','track_monitor')):
            width, height = 14, 20
        elif key.startswith('mcp_phase') or key.endswith('_v_ol'):
            width, height = 20, 16
        elif key.startswith(('track_fx','track_phase')):
            width, height = 16, 20
        else:
            width, height = 20, 20
    elif draw == cookie:
        width = {'play':32, 'record':30}.get(key.split('_')[1],28)
        height = 30
    else:
        width = 24 if draw == cherry else 20
        height = 20
    overhang = 2*border + 2*(draw == cherry)
    if (w,h) != (3*width*scale+2*border, (height+overhang)*scale+2*border):
        raise ValueError('Unexpected button size: '+path)
    if border:
        # REAPER reads overhang from the pink runs on the outside of overlays.
        c.guides.add((0,0))
        for j in range(1+int(2*scale)):
            c.guides.add((w-1,h-1-j))
            if draw == cherry:
                c.guides.add((0,j))
    if draw:
        face = mix(roles['panel'],BISCUIT,.15)
        for i,tint in enumerate((face,mix(face,roles['ink'],.2),mix(face,COCOA,.18))):
            c.x = border/scale + (i+.5)*width
            c.y = border/scale + height/2 + (2 if draw == cherry else 0)
            if i==2:
                c.y += .5
            draw(c,key[:-3] if border else key,roles,tint)
    return c.png()

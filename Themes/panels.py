"""Resizable WALTER panels. Keep the centre clear for track colours and controls."""
import re
from confections import Sprite, mix, BISCUIT, COCOA, CREAM


def layout(text,p):
    text = text.replace("[transMargin{0} 0 transMargin{0} 0]", "[14 0 14 0]")
    # Same width on selection and record arm so adjacent channels stay put.
    widths = dict(tcpLabelLength=152,hideTcpPanBlock=0,tcpMeterBorder=4,tcpMeterWidth=24,
                  mcpWidth=104,mcpWidthSel=104,mcpWidthRecarm=104)
    for name,value in widths.items():
        text,n = re.subn(rf"(?m)^(define_parameter LayoutA-{name}\s+'[^']+'\s+)\d+",
                         lambda m: m[1]+str(value),text)
        if n!=1:
            raise ValueError('Unexpected Default 7 layout parameter: '+name)
    # Default 7 computes contrast from trackcolor even on an uncoloured track.
    ink = ' '.join(map(str,p['ink']))
    text = re.sub(r'(?m)^([ \t]*set tcp\.trackidx\.color[ \t]+)([^\r\n]+)',
                  lambda m: m[1]+'?trackcolor_valid '+m[2]+' ['+ink+']',text)
    # Non-interactive images. Reuse the original size expression for MCP anchoring.
    for panel,box in [('tcp','tcpBgBox'),('mcp','mcpBgBox'),('master.mcp','mcpBgBox')]:
        prefix = panel+'.custom.'
        anchor = re.escape(prefix+box)
        def insert(m):
            frame = prefix+'pfFrame'
            lines = [f"custom {frame} '' 0 '' 'pf_frame'",
                     f"front {frame}"]
            if panel=='tcp':
                lines += ["custom tcp.custom.pfCake '' 0 '' 'pf_cake'",
                          "set pfCakeMinH * Scale 74",
                          "set pfCakeMinW * Scale 175",
                          "set tcp.custom.pfCake h<pfCakeMinH{0} [0] w<pfCakeMinW{0} [0] + [tcp.custom.sectionMeter h] * Scale [-78 -30 72 24]"]
            # Declare decorations just above the opaque panel, below the controls.
            lines.extend([m[0], f'set {frame} {prefix+box}'])
            return '\n'.join(lines)
        text,n = re.subn(rf'(?m)^[ \t]*custom {anchor}[ \t]*\r?\n[ \t]*set {anchor}[ \t]+[^\r\n]*',insert,text)
        if n!=1:
            raise ValueError('Unexpected Default 7 background: '+prefix)
    return text


def frame(s,p):
    size = int(36*s)+2
    c = Sprite(size,size,s)
    for i in range(int(14*s)+1):
        c.guides.update(((i,0),(0,i),(size-1-i,size-1),(size-1,size-1-i)))
    c.x=c.y=size/(2*s)
    # Round off the outside with the colour of the surrounding workspace.
    c.box(0,0,36,36,0,p['base'])
    c.box(0,.3,34,34,10,p['line'])
    c.box(0,-.5,32.2,31.4,9,mix(p['line'],BISCUIT,.5))
    c.box(0,0,31.5,30.5,8.4,None)
    return c.png()


def cake(s,p):
    c=Sprite(int(72*s),int(24*s),s)
    # A slice of layer cake with piped cream, a cherry and a few sprinkles.
    c.x,c.y=54,12
    c.box(0,4,23,12,3,COCOA)
    c.box(0,4,21,10,2,BISCUIT)
    c.box(0,4,21,3,1,p['berry'])
    c.box(0,2,21,1.5,.75,CREAM)
    c.box(0,-1,23,4,2,CREAM)
    for x in (-9,-3,3,9):
        c.dot(x,-1,2.6,CREAM)
    c.line(1,-7,4,-10,1.6,p['mint'])
    c.dot(0,-6,3.5,bytes.fromhex('d3425b'))
    c.dot(-1,-7,1,CREAM)
    for x,y,r,role in [(-18,-3,2,'apricot'),(-28,5,1.4,'berry'),(-38,-1,1,'lavender')]:
        c.dot(x,y,r,p[role])
    c.line(-23,-6,-26,-4,2,p['mint'])
    c.line(-12,8,-16,9,1.6,p['lavender'])
    return c.png()


def accents(s,p):
    # Preserve rounded ends when REAPER stretches the centre under native text.
    def plaque(height,pad):
        w,h=int(40*s)+2,int(height*s)+2
        c=Sprite(w,h,s)
        c.x,c.y=w/(2*s),h/(2*s)
        for i in range(int(13*s)+1):
            c.guides.update(((i,0),(w-1-i,h-1)))
        for i in range(int(pad*s)+1):
            c.guides.update(((0,i),(w-1,h-1-i)))
        return c

    for direction,edge in [('up',1),('down',-1)]:
        for selected in (False,True):
            c=plaque(22,8)
            rim=p['berry'] if selected else p['line']
            fill=p['panel'] if selected else p['paper']
            c.box(0,0,38,21,8,rim)
            c.box(0,-edge*.6,36,18,7,fill)
            c.box(0,-edge*8,23,1,.5,mix(fill,CREAM,.45))
            if selected:
                c.box(0,edge*9,26,2,1,rim)
            yield 'tab_'+direction+('_sel' if selected else ''),c.png()

    for suffix,accent in [('',p['mint']),('_err',p['berry'])]:
        c=plaque(32,12)
        # Cover the rectangular status background beneath transparent corners.
        c.box(0,0,40,32,0,p["base"])
        c.box(0,0,40,32,11,accent)
        c.box(0,0,37,29,10,p['paper'])
        for sign in (-1,1):
            c.dot(sign*14,0,2,accent)
            for y in (-5,5):
                c.dot(sign*14,y,1,BISCUIT)
        yield 'transport_status_bg'+suffix,c.png()

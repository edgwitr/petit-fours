"""Resizable WALTER panels. Keep the centre clear for track colours and controls."""
import re
from confections import Sprite, mix, BISCUIT, COCOA, CREAM


def layout(text,p):
    text = text.replace("[transMargin{0} 0 transMargin{0} 0]", "[14 0 14 0]")
    # Keep the clock at the left edge. Centre the controls in the available
    # space, retaining Default 7 wrapping for narrow and multi-row transports.
    anchor = "custom trans.custom.bg"
    if text.count(anchor)!=1:
        raise ValueError("Unexpected Default 7 transport")
    lines = [
        "set pfGap * Scale [12]",
        "set pfLeft + + * Scale [transMargin] [trans.status{2}] pfGap",
        "set pfFields - [w] [trans.custom.sectionSel]",
        "set pfGroup + + [trans.custom.sectionButtons{2}] pfGap pfFields",
        "set pfNeed + pfLeft pfGroup",
        "set pfFit ?trans_center 0 trans.custom.sectionSel{2}>0 trans.custom.sectionSel{1}==0 w>pfNeed{0} 1 0 0 0",
        "set pfStart / - [w] pfGroup 2",
        "set pfStart pfStart{0}<pfLeft{0} pfLeft .",
        "set pfShift - pfStart [trans.custom.sectionButtons]",
        "set pfRight - + pfStart pfGroup [w]",
    ]
    for name in ("rew","fwd","rec","play","repeat","stop","pause"):
        lines.append(f"set trans.{name} ?pfFit + trans.{name} [pfShift] .")
    for name in ("custom.sectionSel","sel","custom.sectionSig","curtimesig",
                 "custom.sectionBpm","bpm.tap","bpm.edit","timebase","automode",
                 "custom.sectionRate","rate","rate.fader","custom.rateFaderBg"):
        lines.append(f"set trans.{name} ?pfFit + trans.{name} [pfRight] .")
    lines.append("set trans.status ?pfFit + * Scale [transMargin] [0 0 trans.status{2} trans.status{3}] .")
    text = text.replace(anchor, "\n".join(lines)+"\n"+anchor)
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
    anchor='Layout "200%_C" "200"'
    start=text.index(anchor)
    end=text.index('endLayout',start)+len('endLayout')
    tcp=text[:end]+'\n'+waffle(p)
    start=text.index('drawMcp C 2',end)
    stop=text.index('endLayout',start)+len('endLayout')
    return tcp+text[end:stop]+'\n'+mixer(p)+text[stop:]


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


def waffle(p):
    """Independent TCP layout. Scale dimensions, keeping right anchors fluid."""
    def rgb(role):
        return ' '.join(map(str,p[role]))
    layouts=[]
    for name,folder,s in [('Waffle','',1),('150%_Waffle',' "150"',1.5),('200%_Waffle',' "200"',2)]:
        def px(x):
            return round(s*x)
        def rect(x,y,width,height):
            coords=' '.join(str(px(v)) for v in (x,y,width,height))
            offset='[w]' if x<0 else '[0 0 w]' if width<0 else ''
            return ('+ '+offset+' ' if offset else '')+'['+coords+']'
        lines=[f'Layout "{name}"{folder}','clear tcp.*',
               f'set tcp.size [{px(284)} {px(58)} {px(218)}]',
               'custom tcp.custom.waffleFrame \'\' 0 \'\' \'pf_frame\'',
               'set tcp.custom.waffleFrame [0 0 w h]',
               "custom tcp.custom.waffleCake '' 0 '' 'pf_cake'",
               f'set tcp.custom.waffleCake h<{px(81)} [0] + [w h] [{px(-100)} {px(-28)} {px(72)} {px(24)}]',
               'custom tcp.custom.waffleFace',
               'set tcp.custom.waffleFace [0 0 w h]',
               f'set tcp.custom.waffleFace.color ?track_selected [0 0 0 0 {rgb("selected")} 255] [0 0 0 0 {rgb("panel")} 255]',
               'custom tcp.custom.waffleStripe',
               'set tcp.custom.waffleStripe + [0 0 0 h] '+rect(5,8,4,-16),
               f'set tcp.custom.waffleStripe.color ?trackcolor_valid [0 0 0 0 trackcolor_r trackcolor_g trackcolor_b 255] [0 0 0 0 {rgb("berry")} 255]',
               'front tcp.custom.waffleStripe tcp.custom.waffleFrame tcp.custom.waffleCake',
               f'set tcp.label.font [{4 if s==1 else 9 if s==1.5 else 14}]',
               f'set tcp.label.color [{rgb("ink")}]',
               f'set tcp.trackidx.color [{rgb("soft")}]',
               f'set tcp.recinput.color [{rgb("ink")}]']
        # Keep button frames at their native size. Only text and inputs stretch.
        for key,x,y,width in [('trackidx',11,5,22),('label',36,5,-149),
                              ('recarm',-108,5,24),('recmon',-83,5,14),
                              ('fx',-62,5,20),('fxbyp',-42,5,16),
                              ('recmode',36,31,42),('recinput',82,31,-154),('env',-66,31,40)]:
            limit=56 if y==31 else 25
            lines.append(f'set tcp.{key} h<{px(limit)} [0] '+rect(x,y,width,20))
        lines.extend(['set tcp.meter + [0 0 0 h] '+rect(-21,6,15,-12),
                      f'set tcp.folder h<{px(56)} [0] '+rect(11,33,20,14),
                      'set tcp.foldercomp folderstate==1 '+rect(11,4,20,18)+' [0]',
                      'set tcp.trackidx folderstate==1 [0] .',
                      f'set tcp.fxlist h<{px(107)} [0] + [0 0 w h] [{px(35)} {px(59)} {px(-66)} {px(-68)}]',
                      f'set tcp.fxlist.font [{1 if s==1 else 6 if s==1.5 else 11} {px(20)} {px(100)} {px(280)}]',
                      f'set tcp.custom.waffleCake h>{px(107)-1} [0] .',
                      'front tcp.fxlist',
                      'front tcp.meter tcp.folder tcp.foldercomp tcp.trackidx tcp.recinput tcp.recmon tcp.label',
                      'endLayout'])
        layouts.extend(lines)
    return '\n'.join(layouts)+'\n'


def mixer(p):
    """Keep strip width fixed. Use extra height for the insert list."""
    def rgb(role):
        return ' '.join(map(str,p[role]))
    layouts=[]
    for name,folder,s,font in [('Waffle','',1,1),('150%_Waffle',' "150"',1.5,6),('200%_Waffle',' "200"',2,11)]:
        def box(x,y,width,height):
            offset='[0 h]' if y<0 else '[0 0 0 h]' if height<0 else ''
            rect=' '.join(str(round(s*v)) for v in (x,y,width,height))
            return ('+ '+offset+' ' if offset else '')+'['+rect+']'
        layouts.extend([
            f'Layout "{name}"{folder}', 'clear mcp.*',
            'set mcp.size '+box(54,320,0,204),
            "custom mcp.custom.waffleFrame '' 0 '' 'pf_frame'",
            'set mcp.custom.waffleFrame [0 0 w h]',
            'custom mcp.custom.waffleFace',
            'set mcp.custom.waffleFace [0 0 w h]',
            f'set mcp.custom.waffleFace.color ?track_selected [0 0 0 0 {rgb("selected")} 255] [0 0 0 0 {rgb("panel")} 255]',
            'custom mcp.custom.waffleStripe',
            'set mcp.custom.waffleStripe '+box(24,9,24,4),
            f'set mcp.custom.waffleStripe.color ?trackcolor_valid [0 0 0 0 trackcolor_r trackcolor_g trackcolor_b 255] [0 0 0 0 {rgb("berry")} 255]',
            'front mcp.custom.waffleStripe mcp.custom.waffleFrame',
            'set mcp.extmixer.mode [1]',
            f'set insertH h<{round(274*s)} [0] - [h] [{round(226*s)}]',
            'set mcp.extmixer.position insertH{0}>0 + '+box(4,38,46,0)+' [0 0 0 insertH{0}] [0]',
            f'set mcp.fxlist.font [{font} {round(18*s)} {round(40*s)} {round(46*s)}]',
            f'set mcp.label.font [{font}]',
            f'set mcp.label.color [{rgb("ink")}]',
            f'set mcp.trackidx.color [{rgb("soft")}]',
            f'set mcp.volume.label.color [{rgb("ink")}]',
            f'set mcp.volume.label.font [{font}]',
            'set mcp.pan.fadermode [1]',
            'set mcp.meter.readout.color [0 0 0 0 0 0 0 0]',
            *[f'set mcp.meter.scale.color.{state}.{end} [0 0 0 0 0 0 0 0]'
              for state in ('lit','unlit') for end in ('top','bottom')],
        ])
        for k,coords in {
            'trackidx':(3,2,20,17),'label':(2,18,50,18),
            'volume.label':(1,-53,52,18),
            'mute':(5,-29,20,20),'solo':(29,-29,20,20)
        }.items():
            layouts.append(f'set mcp.{k} '+box(*coords))
        layouts.extend([
            'set mcp.pan + [0 insertH{0}] '+box(5,39,20,20),
            'set mcp.io + [0 insertH{0}] '+box(29,39,20,32),
            'set mcp.meter + '+box(5,73,12,-128)+' - [0 insertH{0}] [0 0 0 insertH{0}]',
            'set mcp.volume + '+box(19,73,30,-128)+' - [0 insertH{0}] [0 0 0 insertH{0}]',
        ])
        layouts.extend(['front mcp.extmixer mcp.meter mcp.label mcp.volume mcp.trackidx','endLayout'])
    return '\n'.join(layouts)+'\n'

"""Inspect both generated archives, including references and contrast."""
from pathlib import Path
import re
import struct
import zlib
from zipfile import ZipFile

def luminance(c):
    rgb = [(c >> shift & 255)/255 for shift in (0,8,16)]
    return sum(w*(v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4)
               for w,v in zip((0.2126,0.7152,0.0722),rgb))

def check_controls(z, folder, scale):
    def pixels(key):
        # Generated sprites use one IDAT and unfiltered RGBA rows.
        data = z.read(folder+key+'.png')
        w,h = struct.unpack_from('>II',data,16)
        assert data[37:41] == b'IDAT', key
        raw = zlib.decompress(data[41:41+int.from_bytes(data[33:37],'big')])
        stride = 1+4*w
        assert len(raw) == h*stride and not any(raw[::stride]), key
        return [raw[i+1:i+stride] for i in range(0,len(raw),stride)]

    for group in (["tab_"+d+suffix for d in ("up","down") for suffix in ("","_sel")],
                  ["transport_status_bg","transport_status_bg_err"]):
        images = [tuple(pixels(k)) for k in group]
        assert len(set(images)) == len(group)
        for rows in images:
            assert rows[0].count(bytes.fromhex("ff00ffff")) == int(13*scale)+1
            assert rows[len(rows)//2][len(rows[0])//2+3] == 255
    assert pixels("transport_status_bg")[1][7] == 255
    frame = pixels('pf_frame')
    size = int(36*scale)+2
    assert len(frame)==size and len(frame[0])==size*4
    assert frame[size//2][4*(size//2)+3]==0
    assert frame[0].count(bytes.fromhex('ff00ffff'))==int(14*scale)+1
    cake = pixels('pf_cake')
    assert len(cake)==24*scale and len(cake[0])==72*scale*4 and any(map(any,cake))
    if 'Whipped Cream' in folder:
        for key in ('tcp_labelBlock_bg','tcp_labelBlock_bg_sel','mcp_volbg'):
            rows = pixels(key)
            assert rows[0][:4] in (bytes.fromhex('ffff00ff'),bytes.fromhex('ff00ffff'))
            assert bytes.fromhex('262626ff') not in b''.join(rows)
        if scale==1:
            for key in ('scrollbar','scrollbar_3'):
                rows = pixels(key)
                assert sum(row.count(bytes.fromhex('ff00ffff')) for row in rows)==151
                assert min(rows[8][32:35])>190
                assert len({rows[y][32:36] for y in (8,42,59,76)})==4
            for key in ('meter_bg_h','meter_bg_v','meter_strip_v','meter_strip_h',
                        'meter_strip_v_rms','meter_clip_v','meter_clip_v_rms2'):
                rows = pixels(key)
                assert min(rows[0][:3]) > 190
                if not key.startswith('meter_bg'):
                    assert rows[0][:4] != rows[-1][-4:]
    for role in ('pan','vol','wid'):
        rows = pixels('tcp_'+role+'_knob_stack')
        side = int(20*scale)
        assert len(rows) == 25*side and len(rows[0]) == 4*side
        assert len({tuple(rows[i:i+side]) for i in range(0,len(rows),side)}) == 25
    pink = bytes.fromhex('ff00ffff')
    for part in ("thumb","bg"):
        vol,pan = [pixels("gen_"+k+part+"_horz") for k in ("vol","pan")]
        assert vol != pan
        for rows in (vol,pan):
            if part == "thumb":
                assert rows[-1][:4] == rows[-1][-4:] == pink
            else:
                assert rows[0].count(pink) == rows[-1].count(pink) == int(10*scale)+1
    for key in ('transport_play_ol','track_recarm_off_ol','track_mute_off_ol'):
        rows = pixels(key)
        assert rows[0][:4] == rows[-1][-4:] == pink
        assert sum(row[-4:] == pink for row in rows) == 1+2*scale
    for key in ('track_env_ol','mixer_menu_ol','mcp_env_ol','transSectionBg','tcp_infoblock_bg'):
        rows = pixels(key)
        assert rows[0][:4] == rows[-1][-4:] == pink
    rows = pixels('transport_knob_bg_small')
    assert rows[0][:4] == rows[-1][-4:] == bytes.fromhex('ffff00ff')
    for prefix in ('mcp_env','track_env'):
        assert len({tuple(pixels(prefix+m+'_ol')) for m in
                    ('','_touch','_latch','_write','_read','_preview')}) == 6
    for direction in ('h','v'):
        states = set()
        for mode in ('on','off','empty'):
            key = f'track_fx{mode}_{direction}_ol'
            rows = pixels(key)
            assert rows[0][:4] == rows[-1][-4:] == pink
            assert sum(row[-4:] == pink for row in rows) == 1+2*scale
            width = int((16 if direction=='h' else 20)*scale)*4
            for i in range(3):
                frame = b''.join(row[4+i*width:4+(i+1)*width] for row in rows[1:-1])
                assert any(frame) and frame not in states, (folder,key,i)
                states.add(frame)
    for group, modes in [('envcp_bypass',('on','off')), ('track_phase',('inv','norm')),
                         ('track_monitor',('on','off','auto')), ('mcp_monitor',('on','off','auto'))]:
        assert len({tuple(pixels(group+'_'+m)) for m in modes}) == len(modes)
    rows = pixels('mcp_volthumb')
    assert sum(row[-4:] == pink for row in rows) == {1:10,1.5:16,2:18}[scale]
    assert pixels('tcp_volthumb')[-1][:4] == pink
    faces = set()
    for key in ('toolbar_projprop','toolbar_snap_on','toolbar_snap_off','toolbar_razor_on',
                'toolbar_razor_off','toolbar_marquee_cursor_selection_off','toolbar_marquee_cursor_selection_on',
                'global_off','global_write','transport_basis_quarter','transport_timebase_beat',
                'track_mute_off','track_mute_on','track_solo_off','track_solo_on',
                'track_fx_norm','track_fx_empty','track_fx_dis','transport_pause',
                'transport_pause_on','transport_stop','transport_home','transport_end',
                'transport_next','transport_previous','transport_repeat_off','transport_repeat_on'):
        rows = pixels(key)
        width = len(rows[0])//3
        for x in (0,width,2*width):
            frame = b''.join(row[x:x+width] for row in rows)
            assert any(frame) and frame not in faces, (folder,key,x)
            faces.add(frame)


for name in ['Chocolat', 'Whipped Cream']:
    title = 'Petit Fours - '+name
    path = Path(__file__).resolve().parents[1]/'Themes'/'build'/(title+'.ReaperThemeZip')
    with ZipFile(path) as z:
        assert z.testzip() is None
        text=z.read(title+'.ReaperTheme').decode('latin1')
        assert 'ui_img='+title in text
        if Path('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf').is_file():
            fonts = re.findall(r'^(?:user_font\d+|lb_font2?|tl_font|mi_font|trans_font)=([A-F0-9]+)',text,re.M)
            assert len(fonts)==21
            for font in fonts:
                record = bytes.fromhex(font)
                assert record[28:60].rstrip(b'\0')==b'Arial Rounded MT Bold'
                assert sum(record[:-1])%256==record[-1]
        rc=z.read(title+'/rtconfig.txt').decode('latin1')
        for control in ('status','play','stop','rec','sel','bpm.edit','rate.fader','curtimesig'):
            assert rc.count('set trans.'+control+' ?pfFit ')==1
        for panel in ('tcp','mcp','master.mcp'):
            assert f"custom {panel}.custom.pfFrame '' 0 '' 'pf_frame'" in rc
        assert re.search(r"set trans\.status\.margin\s+\* Scale \[14 0 14 0\]", rc)
        assert "custom tcp.custom.pfCake '' 0 '' 'pf_cake'" in rc
        for variant in ['Waffle','150%_Waffle','200%_Waffle']:
            _,tcp,mcp=rc.split('Layout "'+variant+'"')
            layout=tcp.split('endLayout',1)[0]
            mixer=mcp.split('endLayout',1)[0]
            assert 'front tcp.fxlist' in layout
            assert 'clear mcp.*' in mixer and 'set mcp.extmixer.mode [1]' in mixer
            width={"Waffle":54,"150%_Waffle":81,"200%_Waffle":108}[variant]
            assert f"set mcp.size [{width} " in mixer and "set insertH h<" in mixer
            assert 'set mcp.pan.label' not in mixer and 'set mcp.volume.label ' in mixer
            for field in ('readout.color','scale.color.lit.top','scale.color.lit.bottom',
                          'scale.color.unlit.top','scale.color.unlit.bottom'):
                assert f'set mcp.meter.{field} [0 0 0 0 0 0 0 0]' in mixer
            assert 'set mcp.extmixer.position' in mixer and 'front mcp.extmixer' in mixer
            assert 'clear tcp.*' in layout and 'tcp.meter + [0 0 0 h] + [w]' in layout
            for ctl in ('label','recarm','recmon','recmode','fx','fxbyp','env','recinput'):
                assert 'set tcp.'+ctl+' h<' in layout
            for ctl in ('volume','pan','io','mute','solo'):
                assert 'set tcp.'+ctl+' ' not in layout
                assert 'set mcp.'+ctl+' ' in mixer
            for ctl in ('recarm','recmon','recmode','recinput','env','fx','fxbyp'):
                assert 'set mcp.'+ctl+' ' not in mixer
            for block,ctl,w,h in [(layout,'tcp.recmon',14,20),(layout,'tcp.env',40,20),
                                   (mixer,'mcp.io',20,32),(mixer,'mcp.mute',20,20),
                                   (mixer,'mcp.solo',20,20)]:
                line=next(x for x in block.splitlines() if x.startswith('set '+ctl+' '))
                assert line.endswith(f' {round(w*width/54)} {round(h*width/54)}]'),line
        colors=dict(re.findall(r'^(\w+)=(-?\d+)',text,re.M))
        if name=='Whipped Cream':
            assert '[0 0 0 0 38 38 38' not in rc
            assert colors['col_vuind1']==colors['col_toolbar_frame']
        for front,back in [('col_main_text','col_main_bg'), ('col_tcp_text','col_seltrack'),
                           ('genlist_fg','genlist_bg'), ('genlist_selfg','genlist_selbg'),
                           ('midi_rulerfg','midi_rulerbg'), ('col_tr1_peaks','col_mi_bg'),
                           ('col_tr1_ps2','col_tr1_itembgsel'),('col_trans_fg','col_trans_bg')]:
            a,b=sorted(luminance(int(colors[k])) for k in (front,back))
            assert (b+.05)/(a+.05)>4.5,(title,front,back)
        for key in ('tcpBg','mcpBg','masterTcpBg','masterMcpBg','envcpBg','transBg','transStatus'):
            for ch in 'RGB':
                assert re.search('^define_parameter '+key+'Col'+ch+r'\s',rc,re.M)
        for suffix,scale in [('/',1),('/150/',1.5),('/200/',2)]:
            check_controls(z,title+suffix,scale)
        print(title,len(colors),'settings,',len(z.namelist()),'entries')

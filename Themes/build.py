"""Build local REAPER 7 themes from the user's installed WALTER resources."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import TemporaryDirectory
import argparse
import re
from patisserie import decorate
import panels

HERE = Path(__file__).resolve().parent
DEFAULT = Path.home() / 'Library/Application Support/REAPER/ColorThemes/Default_7.0.ReaperThemeZip'
# Role                 Chocolat   Whipped Cream   REAPER theme keys
COLORS = """
base       1C1518 FFF8EB col_main_bg2 col_mixerbg col_tracklistbg col_arrangebg col_tl_bg col_trans_bg region_lane_bg marker_lane_bg ts_lane_bg midi_rulerbg midi_leftbg midi_trackbg_outer1 docker_bg docker_shadow windowtab_bg vu_gr_bgcol
paper      2B2225 FFFDFC col_tr1_bg midi_trackbg1 midi_inline_trackbg1 genlist_bg midieditorlist_bg col_main_editbk col_main_bg col_buttonbg col_main_3dhl col_transport_editbk docker_unselface io_3dhl
alternate  34292D F7EEDC col_tr2_bg midi_trackbg2 midi_inline_trackbg2 midieditorlist_bg2 midi_trackbg_outer2
panel      47373D F2E4D1 col_toolbar_frame docker_selface col_main_3dsh col_main_textshadow
ink        FFF2DE 392520 col_main_text col_main_text2 genlist_fg genlist_seliafg midieditorlist_seliafg midieditorlist_fg midieditorlist_fg2 col_tcp_text col_tcp_textsel col_tl_fg col_toolbar_text midi_rulerfg midi_ccbut_text col_mi_label_float col_mi_label_float_sel docker_text_sel io_text col_offlinetext vu_gr_fgcol
soft       D1BDB5 695249 col_tl_fg2 docker_text midioct midioct_inline col_main_resize2
line       715660 C5A992 col_tr1_divline col_tr2_divline col_envlane1_divline col_envlane2_divline genlist_grid midieditorlist_grid midi_gridh midi_gridhc col_peaksedge col_peaksedge2 io_3dsh
grid       B299A1 654636 col_gridlines col_gridlines2 col_gridlines3 midi_grid1 midi_grid2 midi_grid3
selected   374B44 D3EBDA selcol_tr1_bg selcol_tr2_bg col_seltrack col_seltrack2 midi_selpitch1 midi_selpitch2 genlist_seliabg midieditorlist_seliabg
mint       6DEBC0 08694F col_toolbar_text_on col_trans_fg playcursor_color genlist_hilite col_vumid col_vumidi col_env1 marker_lane_text region_lane_text midi_noteon_flash marquee_outline areasel_outline col_routingact col_mi_fades
clip       98CFB5 C5EAD8 col_mi_bg col_mi_bg2 midi_pkey1
wave       18372F 124C3B col_tr1_peaks col_tr2_peaks col_mi_label midi_notefg
focus      80FFD2 145A48 col_tr1_itembgsel col_tr2_itembgsel genlist_selbg midieditorlist_selbg midieditorlist_selbg2 midi_notebg
onfocus    113529 FFFFFB col_tr1_ps2 col_tr2_ps2 col_mi_label_sel genlist_selfg midieditorlist_selfg midieditorlist_selfg2 col_peaksedgesel col_peaksedgesel2
frost      A1DDCD 75B99F col_tl_bgsel col_tl_bgsel2 midi_selbg areasel_fill marquee_fill
berry      FF8099 AC2345 col_cursor col_cursor2 midi_editcurs col_vuclip col_fadearm col_env3 env_track_mute col_env9 col_env15
apricot    FFB46F 964414 col_vutop marker marker_edge col_env4 col_env10 col_env16 playrate_edited ts_lane_text toolbararmed_color
lavender   C7ADFF 704392 region region_edge col_env2 col_env8 col_env14 col_tsigmark env_item_pan
sky        8DD4FF 185884 col_env5 col_env11 col_env7 col_env13 env_item_pitch
pistachio  B8E08F 456525 col_env6 col_env12 env_item_vol col_vubot
"""
NAMES = ('Chocolat', 'Whipped Cream')


def palette(index):
    roles, keys = {}, {}
    for line in COLORS.strip().splitlines():
        role, dark, light, *names = line.split()
        rgb = bytes.fromhex((dark, light)[index])
        roles[role] = rgb
        for key in names:
            keys[key] = int.from_bytes(rgb, 'little')
    if index == 1:
        for key in ('col_vuintcol','col_vuind1'):
            keys[key] = int.from_bytes(roles['panel'],'little')
    return roles, keys


def config(data, roles, light):
    # Preserve layout geometry and scaling.
    values = {}
    for name, role in [('tcpBg','panel'), ('mcpBg','panel'), ('masterTcpBg','selected'),
                       ('masterMcpBg','selected'), ('envcpBg','alternate'),
                       ('transBg','base'), ('transStatus','paper')]:
        values.update(zip((name+'Col'+ch for ch in 'RGB'), roles[role]))
    text = data.decode('latin1')
    for key, value in values.items():
        pattern = rf"^(define_parameter\s+{key}\s+'[^']+'\s+)\d+"
        text, count = re.subn(pattern, lambda m: m[1]+str(value), text, flags=re.M)
        if not count:
            raise ValueError('Unsupported WALTER parameter: '+key)
    # These labels use fixed gray in Default 7, independent of the status background.
    for element, role in [('status', 'mint'), ('rate', 'ink'), ('bpm.tap','ink'), ('sel','ink')]:
        rgb = ' '.join(map(str, roles[role]))
        pattern = rf'^(\s*set trans\.{element}\.color[^\r\n]*)\[160 160 160\]'
        text, count = re.subn(pattern, lambda m: m[1]+'['+rgb+']', text, flags=re.M)
        if not count:
            raise ValueError('Unsupported transport text: '+element)
    # Default 7 paints these sections independently of the panel parameters.
    if light:
        def rgb(role):
            return ' '.join(map(str,roles[role]))
        text = re.sub(r'(\[0 0 0 [01] )38 38 38(?=[ \]])',
                      lambda m: m[1]+rgb('paper'),text)
        # Keep custom coloured labels legible on cream, including pale yellows.
        text = re.sub(r'(?m)^([ \t]*set cColorTextOnDark\s+)[^\r\n]+',
                      lambda m: m[1]+'cColorBrightness{0}<115 [trackcolor_r trackcolor_g trackcolor_b] * 0.45 [trackcolor_r trackcolor_g trackcolor_b]',text)
        def foreground(m):
            line = m[0]
            for gray in (150,200,220):
                line = line.replace(f'[{gray} {gray} {gray}]','['+rgb('ink')+']')
            return (line.replace('[255 80 100]', '['+rgb('berry')+']')
                    .replace('[100 100 100 255 255 183 171 255]', '['+rgb('soft')+' 255 '+rgb('berry')+' 255]')
                    .replace('[255 255 255 60 ', '['+rgb('ink')+' 155 ')
                    .replace('[255 255 255 120 ', '['+rgb('ink')+' 170 ')
                    .replace('[42 168 116]', '['+rgb('mint')+']'))
        text = re.sub(r'(?m)^[ \t]*set (?:master\.)?[tm]cp\.(?:label|volume\.label|meter\.[\w.]+)\.color\b[^\r\n]*',foreground,text)
    else:
        text = text.replace('[0 0 0 0 38 38 38]', '[0 0 0 0 43 34 37]')
        text = text.replace('[0 0 0 1 38 38 38 255]', '[0 0 0 1 43 34 37 255]')
    return panels.layout(text,roles).encode('latin1')


def rounded_fonts(text):
    # REAPER serializes a 60-byte LOGFONT followed by its checksum.
    if not Path('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf').is_file():
        return text
    def replace_font(m):
        record = bytes.fromhex(m[2])[:28]+b'Arial Rounded MT Bold'.ljust(32,b'\0')
        return m[1]+(record+bytes([sum(record)%256])).hex().upper()
    return re.sub(r'^((?:user_font\d+|lb_font2?|tl_font|mi_font|trans_font)=)([0-9A-Fa-f]{122})(?=\r?$)',
                  replace_font,text,flags=re.M)


def build(source, directory):
    directory.mkdir(parents=True, exist_ok=True)
    with ZipFile(source) as base:
        theme, = [n for n in base.namelist() if n.lower().endswith('.reapertheme')]
        body = rounded_fonts(base.read(theme).decode('latin1'))
        folder = re.search(r'^ui_img=([^\r\n]+)', body, re.M)[1]
        walter = folder+'/rtconfig.txt'
        for i, name in enumerate(NAMES):
            title = 'Petit Fours - '+name
            roles, keys = palette(i)
            light = name == "Whipped Cream"
            def replace(m):
                if m[1] not in keys:
                    return m[0]
                # Preserve high-byte theme flags, including signed values.
                return m[1]+'='+str((int(m[2]) & ~0xffffff) | keys[m[1]])
            text = re.sub(r'^(\w+)=(-?\d+)(?=\r?$)', replace, body, flags=re.M)
            text = text.replace('ui_img='+folder, 'ui_img='+title)
            dest = directory/(title+'.ReaperThemeZip')
            if dest.resolve() == source.resolve():
                raise ValueError('Refusing to replace the source theme')
            with TemporaryDirectory(dir=directory) as tmp:
                path = Path(tmp)/dest.name
                with ZipFile(path, 'w', ZIP_DEFLATED, compresslevel=2) as out:
                    out.writestr(title+'.ReaperTheme',text.encode('latin1'))
                    for member in base.namelist():
                        if member.startswith(folder+'/'):
                            data = base.read(member)
                            if member == walter:
                                data = config(data, roles, light)
                            elif member.endswith(".png"):
                                data = decorate(member[len(folder)+1:], data, roles, light)
                            out.writestr(title+member[len(folder):],data)
                    # Newer REAPER actions can fall back to Data/toolbar_icons.
                    # Override them locally without changing shared toolbar files.
                    for prefix in ('','150/','200/'):
                        scale = {'':1,'150/':1.5,'200/':2}[prefix]
                        for key,draw in [('frame',panels.frame),('cake',panels.cake)]:
                            out.writestr(title+'/'+prefix+'pf_'+key+'.png',draw(scale,roles))
                        for key,sprite in panels.accents(scale,roles):
                            out.writestr(title+"/"+prefix+key+".png",sprite)
                        template = base.read(folder+'/'+prefix+'toolbar_new.png')
                        for action in ('razor','marquee_cursor_selection'):
                            for state in ('on','off'):
                                icon = f'{prefix}toolbar_{action}_{state}.png'
                                if folder+'/'+icon not in base.namelist():
                                    out.writestr(title+'/'+icon,decorate(icon,template,roles,light))
                with ZipFile(path) as check:
                    if check.testzip() or title+'/rtconfig.txt' not in check.namelist():
                        raise ValueError('Theme validation failed')
                path.replace(dest)
            print(dest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT)
    parser.add_argument('--output', type=Path, default=HERE/'build')
    args = parser.parse_args()
    build(args.source, args.output)

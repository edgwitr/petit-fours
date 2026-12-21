"""One short MIDI note for host tests. No factory or demo dependencies."""
def project(effect, params='-', state='', send=0):
    return f"""<REAPER_PROJECT 0.1 "7.86" 0
  TEMPO 100 4 4
  <TRACK
    MAINSEND {send} 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{effect}" ""
        {params}
      >
{state}      WAK 0 0
    >
    <ITEM
      POSITION 0
      LENGTH 9.6
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        E 0 90 3c 60
        E 960 80 3c 00
        E 14400 b0 7b 00
      >
    >
  >
>
"""

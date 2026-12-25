"""Generate muted REAPER checks from the real instrument sample loops."""
import sys
from native_source import fx, PHYSICAL, host_sections
from probe_project import LocalProject

rate = int(sys.argv[1]) if len(sys.argv)>1 else 0
trial = LocalProject('Physical')
for name in PHYSICAL:
    code = host_sections(fx/(name+'.jsfx')).split('@gfx')[0]
    header, rest = code.split('@block')
    block, sample = rest.split('@sample')
    # No host MIDI in @gfx. Inject notes using the production voice allocator.
    attack = 'slider4' if 'pf_layer_block(slider4,' in block else '1'
    block = block.replace(f'pf_layer_block({attack},10,100,slider5,slider6);',
                          f'layer_attack=pf_env_attack({attack}); layer_hold=1; layer_release=pf_env_release(80); layer_target=layer_gain;')
    sample = sample.replace('spl0=spl1=', 'qa_out=')
    header = header.replace(code.splitlines()[0], 'desc:Physical QA '+name)
    # Check the body independently of the string and the release envelope.
    body_tick = 'bowed_body' if 'function bowed_body(' in header else 'pf_body_tick'
    if name == 'pudding-piano':
        header += '\nfunction qa_board(x) (piano_board(x,0););\n'
        body_tick = 'qa_board'
    if name == 'pudding-bow':
        body_tick = 'bow_radiate'
        header = header.replace('  bow_sound(low,high);','  qa_muted ? 0 : bow_sound(low,high);')
        assert 'qa_muted ?' in header
    body = f"""
    qa_i=qa_tail=qa_late=0;
    loop(ceil(0.4*srate),
      qa_ring=abs({body_tick}(qa_i==0));
      qa_i>0.01*srate ? qa_tail=max(qa_tail,qa_ring);
      qa_i>0.35*srate ? qa_late=max(qa_late,qa_ring);
      qa_i+=1;
    );
    !(qa_tail>0.00001 && qa_late<0.000001) ? qa_bad=1;
    """ if name in ('pudding-bow','pudding-piano') or 'pf_body_init(' in header or 'function bowed_body(' in header else ''
    retrigger = ''
    expression = ''
    if name == 'pudding-piano':
        retrigger = """
      qa_i==0 ? (
        qa_slot=0;
        loop(voices,
          !(qa_slot[0] && qa_slot[11]==1 && qa_slot[14]==qa_slot[3]
            && qa_slot[18]>0 && qa_slot[9]>0) ? qa_bad=1;
          qa_slot+=stride;
        );
        // The shared board and pedal state precede the entire piano voice bank.
        !(event_limit-events==32768*4 && frame==event_limit
          && mode_start==rail_state+16 && contacts==mode_start+4*voices*mode_count
          && attack_gain==contacts+voices*mode_count && knock+voices<=qa_notes) ? qa_bad=1;
      );
      // The seventeenth press steals the oldest slot. The first note-off
      // belongs to the stolen press, so the replacement must stay live.
      qa_i==floor(0.12*srate) ? (
        !(voices==16 && voices*stride<=bends && 0[1]==45 && 0[11]==2
          && 0[14]==age && 0[9]>0) ? qa_bad=1;
      );
      qa_i==floor(0.18*srate) ? (
        !(0[11]==1 && 0[0] && 0[0]!=4) ? qa_bad=1;
      );
        """
        expression = """
    // Both bridges must excite the other end of the same soundboard.
    qa_side=0;
    loop(2,
      qa_i=qa_cross=0;
      loop(ceil(0.4*srate),
        piano_board(qa_i==0 && qa_side,qa_i==0 && !qa_side);
        qa_cross=max(qa_cross,abs(qa_side ? bass_bridge : bridge));
        qa_i+=1;
      );
      !(qa_cross>0.00001 && abs(bass_bridge)+abs(bridge)<0.00001) ? qa_bad=1;
      qa_side+=1;
    );
    // Compare held notes with reference recordings in three 200 ms windows.
    qa_reg=pf_reserve(27);
    qa_r=0;
    loop(9,
      pf_voice_silence(0);
      pf_midi_event(144,min(108,21+12*qa_r),90);
      qa_i=qa_first=qa_mid=qa_end=qa_diff=qa_prev=qa_weight=0;
      loop(ceil(srate*0.98),
        """+sample+"""
        qa_t=qa_i/srate;
        qa_t>=0.03 && qa_t<0.23 ? (
          qa_first+=qa_out^2;
          qa_y=qa_out*(0.5-0.5*cos(2*$pi*(qa_t-0.03)/0.2));
          qa_diff+=(qa_y-qa_prev)^2;
          qa_weight+=qa_y^2; qa_prev=qa_y;
        );
        qa_t>=0.32 && qa_t<0.52 ? qa_mid+=qa_out^2;
        qa_t>=0.78 ? qa_end+=qa_out^2;
        qa_i+=1;
      );
      !(qa_first>0 && qa_weight>0) ? qa_bad=1;
      qa_reg[3*qa_r]=sqrt(qa_diff/qa_weight)*srate/(2*$pi);
      qa_reg[3*qa_r+1]=10*log10(qa_mid/qa_first);
      qa_reg[3*qa_r+2]=10*log10(qa_end/qa_first);
      qa_r+=1;
    );
    // Measure isolated rail motion, then check both key directions.
    pf_voice_silence(0);
    qa_i=qa_up=qa_down=0;
    loop(ceil(0.85*srate),
      qa_i==floor(0.12*srate) ? pf_midi_event(176,64,127);
      qa_i==floor(0.42*srate) ? pf_midi_event(176,64,0);
      """+sample+"""
      qa_i>0.12*srate && qa_i<0.32*srate ? qa_up=max(qa_up,abs(qa_out));
      qa_i>0.42*srate && qa_i<0.62*srate ? qa_down=max(qa_down,abs(qa_out));
      qa_i>0.80*srate && abs(qa_out)>0.00001 ? qa_bad=1;
      qa_i+=1;
    );
    !(min(qa_up,qa_down)>0.00001 && max(qa_up,qa_down)<0.05) ? qa_bad=1;
    qa_case=0;
    loop(4,
      pf_voice_silence(0);
      qa_key=qa_case<2 ? 60 : 89+qa_case-2;
      pf_midi_event(176,64,qa_case==1 ? 127 : 0);
      qa_i=qa_lift=qa_drop=0;
      loop(ceil(0.22*srate),
        qa_i==floor(0.03*srate) ? pf_midi_event(144,qa_key,90);
        qa_i==floor(0.10*srate) ? pf_midi_event(128,qa_key,0);
        qa_i==floor(0.15*srate) ? pf_midi_event(176,64,0);
        """+sample+"""
        qa_i==floor(0.03*srate) ? qa_lift=travel;
        qa_i==floor(0.10*srate) ? qa_drop=travel;
        qa_case==1 && qa_i==floor(0.15*srate) && travel>0.01 ? qa_bad=1;
        qa_i+=1;
      );
      (qa_lift>0.1)!=(qa_case==0 || qa_case==2) ? qa_bad=1;
      (qa_drop>0.1)!=(qa_case==0 || qa_case==2) ? qa_bad=1;
      qa_case+=1;
    );
    // Time the first hammer release at three velocities over the full keyboard.
    qa_prev=100;
    qa_key=21; qa_min=100; qa_long=qa_pairs=qa_loud=0;
    loop(88,
      qa_scale.piano_scale(qa_key);
      !(qa_scale.length_m<qa_prev && qa_scale.density>0 && qa_scale.load>0) ? qa_bad=1;
      qa_prev=qa_scale.length_m;
      qa_v=0;
      loop(3,
        pf_voice_silence(0);
        pf_midi_event(144,qa_key,qa_v==0 ? 48 : qa_v==1 ? 90 : 112);
        """+block+"""
        qa_i=qa_duration=qa_level=0;
        loop(ceil(0.012*srate),
          """+sample+"""
          0[9]>0 ? qa_duration+=1;
          qa_level+=abs(tone);
          qa_i+=1;
        );
        !(qa_duration>0 && !0[9] && qa_level>0.001 && qa_level<10*qa_i) ? qa_bad=1;
        qa_duration*=1000/srate;
        qa_min=min(qa_min,qa_duration); qa_long=max(qa_long,qa_duration);
        qa_v==2 ? (
          qa_duration<qa_soft ? qa_pairs+=1;
          qa_level>qa_low ? qa_loud+=1;
        ) : qa_v==0 ? (qa_soft=qa_duration; qa_low=qa_level;);
        qa_v+=1;
      );
      qa_key+=1;
    );
    qa_pairs<80 || qa_loud<85 ? qa_bad=1;
    pf_voice_silence(0);
    // Re-engage after the earlier pedal tail has fully cleared. The
    // resonator states should reset without erasing their coefficients.
    qa_i=qa_wet=0;
    pf_midi_event(144,60,90);
    pf_midi_event(177,64,127);
    loop(ceil(0.9*srate),
      qa_i==floor(0.1*srate) ? pf_midi_event(176,64,127);
      qa_i==floor(0.2*srate) ? pf_midi_event(128,60,0);
      qa_i==floor(0.5*srate) ? pf_midi_event(176,64,0);
      qa_i==floor(0.6*srate) ? pf_midi_event(176,64,127);
      qa_i==floor(0.65*srate) ? pf_midi_event(176,64,0);
      """+sample+"""
      qa_i<0.1*srate && abs(resonance)>0.000001 ? qa_bad=1;
      qa_i>0.3*srate && qa_i<0.5*srate ? qa_wet=max(qa_wet,abs(resonance));
      qa_i>0.82*srate && (abs(resonance)>0.00001 || abs(sum)>0.00001) ? qa_bad=1;
      qa_i+=1;
    );
    !(qa_wet>0.01 && qa_wet<1) ? qa_bad=1;
    pf_midi_event(177,64,0);
"""
    elif name == 'pudding-mallet':
        # At fixed velocity and strike point, compare the second mode and
        # the late fundamental. Check energy in both oscillators after contact.
        expression = """
    qa_bar=slider1; qa_hardness=slider2; qa_decay=slider3; qa_strike=slider4; qa_tube=slider7;
    // Isolate contact time at fixed impulse, A3/A4, quarter to one ms.
    qa_run=0;
    loop(6,
      qa_q=mode_start;
      prepare(qa_q,(qa_run<3 ? 220 : 440)/srate,0,1.6);
      qa_n=floor(0.5+srate*0.00025*2^(qa_run%3));
      qa_p=0; qa_p[6]=qa_n; qa_p[7]=$pi/qa_n; qa_p[8]=sin(0.5*qa_p[7]);
      qa_p[17]=1; qa_q[6]=qa_q[7]=0;
      loop(qa_n, mallet_drive(qa_p,qa_q); pf_mode_tick(qa_q+4););
      qa_amp=sqrt(qa_q[6]^2+qa_q[7]^2);
      qa_run%3!=0 && qa_amp>=qa_prev ? qa_bad=1;
      qa_prev=qa_amp;
      qa_run+=1;
    );
    qa_j=0;
    loop(6,
      pf_voice_silence(0);
      slider1=0; slider2=qa_j==0 ? 20 : 90; slider7=qa_j==2 ? 100 : 0;
      qa_j==3 ? (slider1=2; slider2=77; slider3=4.5; slider4=38; slider7=32;);
      qa_j==4 ? (slider1=1; slider2=46; slider3=3.2; slider4=41; slider7=41;);
      qa_j==5 ? (slider1=3; slider2=88; slider3=5.8; slider4=34; slider7=0;);
      """+block+"""
      pf_midi_event(144,qa_j>=3 ? 60 : 57,100);
      qa_i=qa_air=0;
      loop(ceil(0.3*srate),
        """+sample+"""
        qa_b=mode_start; qa_air=max(qa_air,abs(qa_b[19]));
        qa_energy=qa_b[2]^2+qa_b[3]^2+qa_b[18]^2+qa_b[19]^2;
        qa_i>0 && !0[6] && qa_finished && qa_energy>qa_last+0.000000001 ? qa_bad=1;
        qa_finished=!0[6]; qa_last=qa_energy;
        qa_i==ceil(0.01*srate) ? qa_upper=sqrt(qa_b[6]^2+qa_b[7]^2);
        qa_j>=3 ? (
          qa_ratio=10*log10(max(0.000000000001,qa_b[6]^2+qa_b[7]^2)/max(0.000000000001,qa_b[2]^2+qa_b[3]^2));
          qa_i==floor(0.01*srate) ? qa_attack=qa_ratio;
        );
        qa_i+=1;
      );
      qa_j==0 ? qa_soft=qa_upper :
      qa_j==1 ? (
        qa_hard=qa_upper; qa_dry=qa_energy;
        !(qa_air==0 && qa_hard>qa_soft*1.2) ? qa_bad=1;
      ) : qa_j==2 ? (
        qa_loss=10*log10(qa_energy/qa_dry);
        !(qa_air>0.01 && qa_loss < -3 && qa_loss > -60) ? qa_bad=1;
      ) : (
        qa_multiple=atan2(qa_b[5],qa_b[4])/atan2(qa_b[1],qa_b[0]);
        !(abs(qa_multiple-(qa_j==5 ? 2.72 : 4))<0.001) ? qa_bad=1;
        qa_j==3 ? (
          !(qa_attack > -18 && qa_attack < -6 && qa_ratio < -30) ? qa_bad=1;
        ) : qa_j==4 ? qa_marimba=qa_ratio : (
          !(qa_marimba < -25 && qa_ratio > -12 && qa_ratio < 0 && qa_air==0) ? qa_bad=1;
        );
      );
      qa_j+=1;
    );
    // Compare early high-frequency energy (first difference) at fixed level.
    qa_j=0;
    loop(4,
      pf_voice_silence(0);
      slider1=qa_j<2 ? 0 : 3; slider4=qa_j<2 ? 29 : 34;
      slider2=qa_j%2 ? 100 : qa_j<2 ? 74 : 88;
      slider3=qa_j<2 ? 1.3 : 5.8; slider7=qa_j<2 ? 72 : 0;
      """+block+"""
      pf_midi_event(144,qa_j<2 ? 62 : 86,100);
      qa_i=qa_diff=qa_last=qa_peak=0;
      loop(ceil(0.03*srate),
        """+sample+"""
        qa_i==0 ? qa_samples=0[6]+1;
        qa_i<0.005*srate ? qa_diff+=(qa_out-qa_last)^2;
        qa_peak=max(qa_peak,abs(qa_out));
        qa_last=qa_out; qa_i+=1;
      );
      !(qa_peak>0 && qa_peak<1 && 0[10]==0) ? qa_bad=1;
      qa_j%2 ? (
        qa_delta=10*log10(qa_diff/qa_ref);
        !(qa_samples<qa_length && qa_delta>1 && (qa_j==3 || qa_delta<4)) ? qa_bad=1;
        qa_j==1 ? qa_wood=qa_delta : qa_steel=qa_delta;
      ) : (qa_ref=qa_diff; qa_length=qa_samples;);
      qa_j+=1;
    );
    slider1=qa_bar; slider2=qa_hardness; slider3=qa_decay; slider4=qa_strike; slider7=qa_tube;
"""
    elif name == 'pudding-cello':
        # G2, then a stopped E3 on the D string, then A3 after a rest.
        expression = """
    // No reference recording needed. Compare upper partials in two G2 windows.
    qa_j=qa_sway_min=qa_sway_max=0;
    qa_bins=pf_reserve(32);
    memset(qa_bins,0,32);
    pf_midi_event(144,43,100);
    loop(ceil(0.9*srate),
      """+sample+"""
      qa_t=qa_j/srate;
      qa_t>=0.3 ? (
        qa_sway_min=min(qa_sway_min,sway);
        qa_sway_max=max(qa_sway_max,sway);
      );
      qa_t>=0.1 && qa_t<0.3 || qa_t>=0.7 && qa_t<0.9 ? (
        qa_bin=qa_bins+16*(qa_t>=0.7);
        qa_a=2*$pi*qa_t*440*2^((43-69)/12);
        qa_y=qa_out*(0.5+0.5*cos(10*$pi*qa_t));
        qa_k=1;
        loop(8,
          qa_bin[0]+=qa_y*cos(qa_k*qa_a);
          qa_bin[1]+=qa_y*sin(qa_k*qa_a);
          qa_bin+=2; qa_k+=1;
        );
      );
      qa_j+=1;
    );
    qa_bin=qa_bins;
    loop(2,
      qa_low=qa_high=0;
      loop(8, qa_low+=qa_bin[0]^2; qa_high+=qa_bin[8]^2; qa_bin+=1;);
      qa_first=qa_last;
      qa_last=100*qa_high/max(0.000000000001,qa_low+qa_high);
      qa_bin+=8;
    );
    !(qa_sway_max-qa_sway_min>0.001 && max(abs(qa_sway_min),abs(qa_sway_max))<=0.065) ? qa_bad=1;
    // The direction of the spectral change varies with bow friction.
    !(min(qa_first,qa_last)>10 && max(qa_first,qa_last)<30) ? qa_bad=1;
    pf_voice_silence(0);
    // Sustain the bass under E3 -> F3, then release E3 after the change.
    qa_i=0;
    loop(ceil(0.8*srate),
      qa_i==0 ? pf_midi_event(144,43,100);
      qa_i==floor(0.12*srate) ? pf_midi_event(144,52,100);
      qa_i==floor(0.17*srate) ? pf_midi_event(144,53,95);
      qa_i==floor(0.18*srate) ? pf_midi_event(128,52,0);
      qa_i==floor(0.2*srate) ? pf_midi_event(176,123,0);
      // Two new keys on an already sounding string must remain two notes.
      qa_i==floor(0.28*srate) ? pf_midi_event(144,50,100);
      qa_i==floor(0.36*srate) ? (pf_midi_event(144,52,100); pf_midi_event(144,54,100););
      qa_i==floor(0.4*srate) ? pf_midi_event(176,123,0);
      qa_i==floor(0.75*srate) ? pf_midi_event(144,57,100);
      qa_i==floor(0.17*srate) ? (qa_head=stride[16]; qa_dir=stride[8];);
      qa_i==floor(0.795*srate) ? pf_midi_event(128,57,0);
      qa_i==floor(0.799*srate) ? (qa_pos=0[16]; pf_midi_event(144,57,90););
      """+sample+"""
      qa_i==floor(0.16*srate) ? (
        qa_carry=stride[10];
        !(qa_carry>0.5 && muting[2]>0.99 && muting[0]+muting[1]+muting[3]<0.001) ? qa_bad=1;
      );
      qa_i==floor(0.17*srate) ? (
        qa_new=2*stride;
        !(abs(stride[15]-pf_pitch(stride))<0.000000001 && finger[1]>0.9 && !finger[0]) ? qa_bad=1;
        !(0[0]==2 && stride[0]==2 && stride[1]==53 && !qa_new[0] && stride[8]==qa_dir && stride[16]==qa_head+steps) ? qa_bad=1;
      );
      qa_i==floor(0.19*srate) && (stride[0]!=2 || finger[1]>0.01) ? qa_bad=1;
      qa_i==floor(0.37*srate) ? (
        qa_p=qa_held=0;
        loop(voices, qa_p[0] && qa_p[0]!=4 ? qa_held+=1; qa_p+=stride;);
        qa_held!=2 ? qa_bad=1;
      );
      qa_i==floor(0.75*srate) ? (
        qa_rest=0[10];
        !(qa_rest<0.001 && muting[2]<0.001 && 0[8]==1) ? qa_bad=1;
      );
      qa_i==floor(0.799*srate) ? (
        !(0[0]==1 && 0[8]==-1 && 0[16]==qa_pos+steps && !stride[0]) ? qa_bad=1;
      );
      qa_i+=1;
    );
    pf_voice_silence(0);
    // Same pitch on the D and A strings. A preference change must not
    // move a held voice. Separate re-bows in place, Slur crosses strings.
    qa_trial=0;
    loop(2,
      bow_motion=0; preferred=3; bow_style=qa_trial+1;
      !(cello_string(43)==1 && cello_string(57)==2) ? qa_bad=1;
      pf_midi_event(144,57,100);
      qa_i=0;
      loop(ceil(0.17*srate),
        qa_i==floor(0.1*srate) ? preferred=qa_trial ? 4 : 3;
        qa_i==floor(0.12*srate) ? pf_midi_event(144,59,100);
        """+sample+"""
        qa_i==floor(0.11*srate) && (strings[0]!=2 || !stopped[2]) ? qa_bad=1;
        qa_i==floor(0.12*srate) ? (
          qa_trial ? (
            !(strings[0]==2 && strings[1]==3 && stride[5]>0.1 && stride[8]==0[8] && stride[16]==steps) ? qa_bad=1;
          ) : (
            !(0[1]==59 && 0[8]==-1 && 0[16]>steps && !stride[0]) ? qa_bad=1;
          );
        );
        qa_i+=1;
      );
      pf_voice_silence(0); qa_trial+=1;
    );
    preferred=bow_style=0;
    // E4 on D and A. Compare H6/H1 before contact smoothing, at the
    // body input, in bridge feedback and in the final radiated signal.
    qa_trial=0;
    loop(2,
      preferred=3+qa_trial;
      pf_midi_event(144,64,100);
      memset(qa_bins,0,20);
      qa_i=0;
      loop(ceil(0.93*srate),
        """+sample.replace('    // Average the bridge force', '    qa_raw=force*impedance*amp;\n    // Average the bridge force')+"""
        qa_i>=0.74*srate ? (
          qa_t=qa_i/srate;
          qa_a=qa_t*2*$pi*440*2^(-5/12);
          qa_w=0.5-0.5*cos(2*$pi*(qa_t-0.74)/0.19);
          qa_b=qa_bins; qa_k=0;
          loop(5,
            qa_v=qa_w*(qa_k==0 ? qa_raw : qa_k==1 ? force*amp : qa_k==2 ? sum : qa_k==3 ? bridge_motion : qa_out);
            qa_b[0]+=qa_v*cos(qa_a); qa_b[1]+=qa_v*sin(qa_a);
            qa_b[2]+=qa_v*cos(6*qa_a); qa_b[3]+=qa_v*sin(6*qa_a);
            qa_b+=4; qa_k+=1;
          );
        );
        qa_i+=1;
      );
      qa_b=qa_bins; qa_row_out=qa_bins+20+5*qa_trial;
      loop(5,
        qa_fund=qa_b[0]^2+qa_b[1]^2;
        !(qa_fund>0.00000001) ? qa_bad=1;
        qa_row_out[0]=10*log10(max(0.000000000001,qa_b[2]^2+qa_b[3]^2)/max(0.000000000001,qa_fund));
        qa_b+=4; qa_row_out+=1;
      );
      pf_voice_silence(0); qa_trial+=1;
    );
    preferred=0;
"""
    elif name == 'pudding-bow':
        # Count slip onsets over 40 free periods after ten periods of run-in.
        expression = """
    // Match the two Iowa comparison windows used for Prelude.
    qa_bins=pf_reserve(32); qa_shares=pf_reserve(8);
    qa_n=0;
    loop(4,
      pf_voice_silence(0);
      qa_key=qa_n==3 ? 59 : 43+7*qa_n;
      pf_midi_event(144,qa_key,100);
      """+block+"""
      qa_i=qa_window=0;
      memset(qa_bins,0,32);
      loop(ceil(0.96*srate),
        """+sample+"""
        qa_t=qa_i/srate-(qa_window ? 0.70 : 0.17);
        qa_t>=0 && qa_t<0.25 ? (
          qa_a=2*$pi*qa_i*pf_note_step(qa_key,base_hz);
          qa_w=pf_hann(qa_t*4)*qa_out;
          qa_k=1; qa_bin=qa_bins;
          loop(16,
            qa_bin[0]+=qa_w*cos(qa_a*qa_k); qa_bin[1]+=qa_w*sin(qa_a*qa_k);
            qa_bin+=2; qa_k+=1;
          );
        ) : qa_t>=0.25 && qa_window<2 ? (
          qa_bin=qa_bins; qa_k=qa_total=qa_high=0;
          loop(16,
            qa_pow=qa_bin[0]^2+qa_bin[1]^2;
            qa_total+=qa_pow; qa_k>=4 ? qa_high+=qa_pow;
            qa_bin+=2; qa_k+=1;
          );
          !(qa_total>1) ? qa_bad=1;
          qa_shares[2*qa_n+qa_window]=100*qa_high/qa_total;
          memset(qa_bins,0,32);
          qa_window+=1;
        );
        qa_i+=1;
      );
      qa_n+=1;
    );
    // Overlapping B3 to A3 carries the stroke. A lifted finger or
    // another channel starts from rest, even with a release tail.
    qa_case=0;
    loop(3,
      pf_voice_silence(0); pf_voice_silence(1);
      pf_midi_event(144,59,90);
      """+block+"""
      loop(ceil(0.12*srate),
        """+sample+"""
      );
      qa_case==1 ? pf_midi_event(128,59,0);
      pf_midi_event(qa_case==2 ? 145 : 144,57,90);
      """+sample+"""
      (stride[6]>576)!=(qa_case==0) ? qa_bad=1;
      qa_case+=1;
    );
    pf_voice_silence(1);
    // Same D3 and integration clock at both rates. Remove only hair noise.
    qa_frames=ceil(0.2*srate);
    qa_ref=pf_reserve(qa_frames);
    qa_saved=coupling; qa_trial=qa_delta=qa_energy=0;
    loop(2,
      pf_voice_silence(0);
      pf_midi_event(144,50,127);
      """+block+"""
      front=rear=breath=bridge_motion=0;
      qa_i=0; loop(body_modes,body[qa_i]=body[qa_i+1]=0; qa_i+=4;);
      coupling=qa_saved*qa_trial;
      qa_i=0;
      loop(qa_frames,
        """+sample.replace('pf_noise()', '0')+"""
        qa_trial ? qa_delta+=(sum-qa_ref[qa_i])^2 : (
          qa_ref[qa_i]=sum; qa_energy+=sum^2;
        );
        qa_i+=1;
      );
      qa_trial+=1;
    );
    qa_change=sqrt(qa_delta/qa_energy);
    !(qa_change>0.0001 && qa_change<2) ? qa_bad=1;
    // With radiation weights removed the bridge must still move.
    coupling=qa_saved*4; qa_muted=1;
    qa_i=qa_drive=qa_motion=qa_leak=qa_max=0;
    pf_voice_silence(0);
    """+block+"""
    loop(ceil(srate*1.25),
      qa_i==0 ? (
        qa_n=0;
        loop(8,pf_midi_event(144,36+qa_n*5,127); qa_n+=1;);
      );
      qa_i==floor(0.8*srate) ? pf_midi_event(176,123,0);
      """+sample+"""
      qa_drive=max(qa_drive,abs(sum));
      qa_motion=max(qa_motion,abs(bridge_motion));
      qa_leak=max(qa_leak,abs(qa_out));
      qa_i>srate*1.2 ? qa_max=max(qa_max,abs(bridge_motion));
      qa_i+=1;
    );
    !(qa_drive>0.01 && qa_drive<30 && qa_motion>0.000001 && qa_leak==0 && qa_max<0.00000001) ? qa_bad=1;
    coupling=qa_saved; bridge_motion=qa_muted=0;
    qa_trial=0;
    loop(3,
      pf_voice_silence(0);
      pf_midi_event(144,60,112);
      slider1=qa_trial==2 ? 60 : 50;
      slider2=qa_trial==0 ? 65 : 80;
      """+block+"""
      bow_reset(mode_start);
      qa_i=qa_slips=0;
      loop(4800,
        qa_prev=0[7];
        bow_tick(0,mode_start,pickup);
        qa_i>=960 && !qa_prev && 0[7] ? qa_slips+=1;
        qa_i+=1;
      );
      qa_results[6+qa_trial]=qa_slips;
      qa_trial==1 ? (qa_slips<55 ? qa_bad=1;) : (abs(qa_slips-40)>2 ? qa_bad=1;);
      qa_trial+=1;
    );
    slider1=50; slider2=65;
"""
    elif 'pf_wind_envelope(' in sample:
        expression = """
    qa_v=0; qa_prev=0;
    loop(3,
      qa_i=qa_power=0;
      pf_midi_event(144,67,qa_v==0 ? 20 : qa_v==1 ? 52 : 100);
      loop(ceil(0.6*srate),
        qa_i==floor(0.35*srate) ? pf_midi_event(128,67,0);
        """+sample+"""
        qa_i>=0.15*srate && qa_i<0.35*srate ? qa_power+=qa_out*qa_out;
        qa_i+=1;
      );
      qa_rms=sqrt(qa_power/(0.2*srate));
      !(qa_rms>max(0.0001,qa_prev*1.1)) ? qa_bad=1;
      qa_results[6+qa_v]=qa_prev=qa_rms; qa_v+=1;
    );
"""
    pitches = {'pudding-cello': (36,48,57,59,60,64), 'pudding-violin': (62,76,90)}.get(name, (40,64,88))
    rows = len(pitches)
    notes = ''.join(f'qa_notes[{i}]={note};' for i,note in enumerate(pitches))
    # Compare the fundamental with total power in the second Hann window.
    depth = """
    qa_note==57 || qa_note==59 || qa_note==64 ? (
      qa_share=3*(qa_re^2+qa_im^2)/(0.2*srate*qa_power);
      !(qa_share>0.04 && qa_share<0.8) ? qa_bad=1;
    );
    """ if name=='pudding-cello' else ''

    test = header+f'''
qa_rows={rows}; qa_notes=pf_reserve(qa_rows);
{notes}
qa_results=pf_reserve({max(9,2*rows)});
@gfx 620 {270+40*(rows-3)+50*(name=="pudding-cello")+110*(name=="pudding-bow")+245*(name=="pudding-piano")}
'''+'''
gfx_setfont(1,"Arial",16);
gfx_set(0.12,0.08,0.09); gfx_rect(0,0,gfx_w,gfx_h);
gfx_set(1,0.87,0.76);
qa_row=0;
loop(qa_rows,
  !qa_done ? (
    pf_voice_silence(0);
    qa_note=qa_notes[qa_row];
    qa_hz=440*2^((qa_note-69)/12);
    qa_i=qa_re=qa_im=qa_peak=qa_power=0;
    pf_midi_event(144,qa_note,112);
    '''+block+'''
    loop(ceil(srate*0.95),
      qa_i==floor(0.5*srate) ? pf_midi_event(128,qa_note,0);
      '''+sample+'''
      qa_peak=max(qa_peak,abs(qa_out));
      qa_i>0.9*srate && abs(qa_out)>0.00001 ? qa_bad=1;
      qa_i>=0.1*srate && qa_i<0.5*srate ? (
        qa_t=qa_i/srate;
        qa_a=qa_t*qa_hz*2*$pi;
        qa_w=0.5-0.5*cos(2*$pi*(qa_t-0.1)/0.2);
        qa_power+=(qa_w*qa_out)^2;
        qa_re+=qa_w*qa_out*cos(qa_a); qa_im-=qa_w*qa_out*sin(qa_a);
        qa_i==floor(0.3*srate)-1 ? (
          qa_x=qa_re; qa_y=qa_im; qa_re=qa_im=qa_power=0;
        );
      );
      qa_i+=1;
    );
    '''+depth+'''
    qa_drift=atan2(qa_im*qa_x-qa_re*qa_y,qa_re*qa_x+qa_im*qa_y);
    qa_cents=1200*log(1+qa_drift/(0.4*$pi*qa_hz))/log(2);
    !(abs(qa_cents)<3 && qa_peak<1 && min(qa_x^2+qa_y^2,qa_re^2+qa_im^2)>1) ? qa_bad=1;
    qa_results[qa_row]=qa_cents; qa_results[qa_row+qa_rows]=qa_peak;
  );
  gfx_x=20; gfx_y=62+40*qa_row;
  gfx_printf("MIDI %d     %.3f cents     peak %.4f",qa_notes[qa_row],qa_results[qa_row],qa_results[qa_row+qa_rows]);
  qa_row+=1;
);
!qa_done ? (
    '''+body+'''
    pf_voice_silence(0);
    qa_i=qa_chord=0;
    '''+block+'''
    loop(ceil(srate*0.75),
      qa_i==0 ? (qa_n=0; loop(voices, pf_midi_event(144,45+floor(32*qa_n/voices),90); qa_n+=1;););
      qa_i==floor(0.12*srate) ? pf_midi_event(144,45,100);
      qa_i==floor(0.18*srate) ? pf_midi_event(128,45,0);
      qa_i==floor(0.25*srate) ? pf_midi_event(176,123,0);
      '''+sample+'''
      '''+retrigger+'''
      qa_chord=max(qa_chord,abs(qa_out));
      qa_i>0.7*srate && abs(qa_out)>0.00001 ? qa_bad=1;
      qa_i+=1;
    );
    !(qa_chord>0.001 && qa_chord<1) ? qa_bad=1;
    '''+expression+'''
);
gfx_x=20; gfx_y=68+40*qa_rows; gfx_printf("%d voices + retrigger: %.4f peak",voices,qa_chord);
gfx_x=20; gfx_y=93+40*qa_rows;
'''+('gfx_printf("Body impulse: %.6f at 10+ ms, %.8f at 350+ ms",qa_tail,qa_late);' if body else '')+'''
gfx_x=20; gfx_y=118+40*qa_rows;
'''+('''
gfx_x=20;gfx_y=330;gfx_printf("MIDI     RMS Hz    320 / 780 ms (dB relative to 30 ms)");
qa_r=0;
loop(9,
  gfx_x=20+290*floor(qa_r/5);gfx_y=355+22*(qa_r%5);
  gfx_printf("%3d       %4.0f       %5.1f / %5.1f",min(108,21+12*qa_r),qa_reg[3*qa_r],qa_reg[3*qa_r+1],qa_reg[3*qa_r+2]);
  qa_r+=1;
);
'''+'gfx_x=20;gfx_y=300;gfx_printf("Rail down/up peak: %.6f / %.6f",qa_up,qa_down);gfx_x=20;gfx_y=238;gfx_printf("CC64 sympathetic peak %.4f",qa_wet);gfx_x=20;gfx_y=268;gfx_printf("88 keys: %.3f-%.3f ms    shorter %d    stronger %d",qa_min,qa_long,qa_pairs,qa_loud);' if name=='pudding-piano' else
     '''
gfx_y=212; gfx_x=20;
gfx_printf("Hard first 5 ms difference energy: wood %.2f / steel %.2f dB",qa_wood,qa_steel);
gfx_y=231; gfx_x=20;
gfx_printf("Mode 2 soft / hard %.3f / %.3f    Tube at 300 ms %.2f dB",qa_soft,qa_hard,qa_loss);
gfx_y=250; gfx_x=20;
gfx_printf("Mode 2 at 300 ms: Marimba %.2f / Glockenspiel %.2f dB",qa_marimba,qa_ratio);
''' if name=='pudding-mallet' else
     'gfx_printf("G2  H5-8 / H1-8: %.1f%% -> %.1f%%    Bow: %.2f / %.2f",qa_first,qa_last,qa_carry,qa_rest);' +
     '''
gfx_x=20; gfx_y=382;
gfx_printf("E4 H6/H1 dB    D    %.1f    %.1f    %.1f    %.1f    %.1f",qa_bins[20],qa_bins[21],qa_bins[22],qa_bins[23],qa_bins[24]);
gfx_x=20; gfx_y=404;
gfx_printf("E4 H6/H1 dB    A    %.1f    %.1f    %.1f    %.1f    %.1f",qa_bins[25],qa_bins[26],qa_bins[27],qa_bins[28],qa_bins[29]);
''' if name=='pudding-cello'  else
     'gfx_y=237; gfx_printf("Return on/off: %.3f%% RMS difference",100*qa_change); gfx_x=20; gfx_y=260; gfx_printf("4x coupling: drive %.3f motion %.7f leak %.7f tail %.9f",qa_drive,qa_motion,qa_leak,qa_max); gfx_x=20; gfx_y=283;' +
     'gfx_x=20;gfx_y=310;gfx_printf("H5-16 %% early / late       G2 %.1f / %.1f      D3 %.1f / %.1f",qa_shares[0],qa_shares[1],qa_shares[2],qa_shares[3]);' +
     'gfx_x=20;gfx_y=336;gfx_printf("                                   A3 %.1f / %.1f      B3 %.1f / %.1f",qa_shares[4],qa_shares[5],qa_shares[6],qa_shares[7]);gfx_x=20;gfx_y=283;' +
     'gfx_printf("Slips / 40 periods: default %.0f   pressure 80 %.0f   speed 60 + pressure 80 %.0f",qa_results[6],qa_results[7],qa_results[8]);' if name=='pudding-bow' else
     'gfx_printf("Velocity 20/52/100 RMS %.5f %.5f %.5f",qa_results[6],qa_results[7],qa_results[8]);' if expression else '')+'''
qa_done=1; gfx_x=20; gfx_y=20;
gfx_printf("'''+name+'''   %d Hz    pitch / release   %s",srate,qa_bad ? "FAIL" : "PASS");
'''
    trial.muted(name, [trial.block(name+'-pitch-check.jsfx', test)], rate)

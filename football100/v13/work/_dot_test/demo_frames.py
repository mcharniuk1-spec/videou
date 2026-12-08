#!/usr/bin/env python3
"""Full-size (1080x1920) QC frames at transition start/half/end, quiz phase boundaries, hero/marker/bars cards -> demo_full_<name>.png"""
import subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FR = {'hook_1.0':1.0,'quiz_enter_2.3':2.3,'quiz_optA_2.8':2.8,'quiz_optB_3.3':3.3,'quiz_optC_3.8':3.8,'quiz_ask_end_5.3':5.3,'quiz_pill_5.8':5.8,
 'tr1_dotwipe_start_5.95':5.95,'tr1_dotwipe_half_6.3':6.3,'tr1_dotwipe_end_6.65':6.65,'marker_8.0':8.0,
 'tr2_halftone_start_9.55':9.55,'tr2_halftone_half_9.9':9.9,'tr2_halftone_end_10.3':10.3,'hero_status_11.0':11.0,
 'tr3_hourglass_start_13.05':13.05,'tr3_hourglass_half_13.5':13.5,'tr3_hourglass_end_13.95':13.95,'hero_name_14.7':14.7,'bars_card_16.3':16.3,
 'tr4_streak_start_16.85':16.85,'tr4_streak_half_17.1':17.1,'tr4_streak_end_17.4':17.4,'hero_number_18.5':18.5,
 'think_start_19.7':19.7,'think_mid_20.95':20.95,'think_end_21.8':21.8,'reveal_start_22.0':22.0,'reveal_mid_22.9':22.9,'reveal_hold_24.0':24.0,'closer_24.6':24.6,'endcard_25.5':25.5}
for k, t in FR.items():
    n = round(t * 30)
    subprocess.run(['ffmpeg','-v','error','-y','-i','DOT_DEMO.mp4','-vf',f'select=eq(n\\,{n})','-frames:v','1',f'demo_full_{k}.png'], check=True)
print(len(FR), 'frames')

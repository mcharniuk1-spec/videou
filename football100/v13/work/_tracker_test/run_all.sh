#!/bin/bash
cd "<VIDEO_OPS>/research/football100"
T=v13/work/_tracker_test; S=v10/production/118/mls-guaranteed-pay/media/mls-son-training.mp4; F=v13/work/_tracker_test/dl/fifa_mbappe_final_brace.mp4
P="python3 v13/tools/prep_clip.py"
$P --src $S --in 20.6 --out 24.0 --subject-t 21.5 --subject-box 0.4688,0.1472,0.1346,0.8310 --zoom-base 1.0 --blur 1.0 --notes "test: close-up reaction, MLS training footage" --out-file $T/t1_closeup.mp4 --keep > $T/t1.log 2>&1 &
$P --src $S --in 26.0 --out 29.4 --subject-t 26.5 --subject-box 0.3641,0.1056,0.1424,0.8116 --zoom-base 1.0 --zoom-punch 1.25 --event-t 28.0 --event-kind strike --blur 1.0 --notes "test: medium tracking shot" --out-file $T/t2_medium.mp4 --keep > $T/t2.log 2>&1 &
$P --src $S --in 50.0 --out 54.0 --subject-t 50.2 --subject-box 0.3469,0.3083,0.1346,0.6282 --event-t 52.75 --event-kind strike --zoom-base 1.0 --zoom-punch 1.4 --slowmo 52.0:53.4:0.5 --blur 1.0 --notes "test: wide-ish strike, slow-mo + punch-in" --out-file $T/t3_strike_slowmo.mp4 --keep > $T/t3.log 2>&1 &
wait
$P --src $F --in 5.6 --out 9.0 --subject-t 6.0 --subject-box 0.2900,0.3663,0.0253,0.0837 --event-t 6.70 --event-kind goal --zoom-base 1.0 --zoom-punch 1.5 --slowmo 6.3:7.3:0.5 --blur 1.0 --src-url "https://www.youtube.com/watch?v=UO2S8hdJ4kA" --notes "test: broadcast wide, tiny player (FIFA official upload, uncleared)" --out-file $T/t4_goal_wide.mp4 --keep > $T/t4.log 2>&1 &
$P --src $F --in 5.6 --out 9.0 --subject-t 6.0 --subject-box 0.2900,0.3663,0.0253,0.0837 --event-t 6.70 --event-kind goal --zoom-base 1.0 --zoom-punch 1.5 --slowmo 6.3:7.3:0.5 --slowmo-method blend --blur 0 --grade none --out-file $T/t5_goal_wide_blend_noblur.mp4 --keep > $T/t5.log 2>&1 &
wait
echo ALLDONE > $T/run_all.done

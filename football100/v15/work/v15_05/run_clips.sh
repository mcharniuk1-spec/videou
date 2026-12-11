#!/bin/bash
cd "<VIDEO_OPS>/research/football100"
W=v15/work/v15_05; R=$W/raw
run(){ id=$1; shift; python3 v13/tools/prep_clip.py --out-file $W/clips/$id.mp4 --json $W/clips/$id.json --blur 1.0 --grade subtle "$@" > $W/logs/clip_$id.log 2>&1; echo "$id rc=$?"; }
run 01 --src $R/m05.mp4 --in 1.0 --out 7.4 --subject-t 4.5 --subject-box 0.64,0.37,0.11,0.45 --event-t 4.3 --event-kind strike --zoom-punch 1.2 --slowmo 3.5:6.0:0.5 --src-url "https://www.youtube.com/watch?v=MbXVuIurTWw&t=100s" --notes "Gyokeres arm block 96' (90+6) goal-line angle" &
run 02 --src $R/m09.mp4 --in 10.8 --out 14.8 --subject-t 12.5 --subject-box 0.7969,0.1889,0.1818,0.8009 --slowmo 10.8:14.8:0.58 --event-kind talk --src-url "https://www.youtube.com/watch?v=lhQX4Eupap8&t=585s" --notes "City players around referee at full time" &
run 03 --src $R/m01.mp4 --in 0.0 --out 8.3 --subject-t 6.0 --subject-box 0.2375,0.2556,0.3005,0.6454 --src-url "https://www.youtube.com/watch?v=lhQX4Eupap8" --notes "Emirates aerial + teams walk out" &
wait
run 04 --src $R/m03.mp4 --in 4.0 --out 8.5 --subject-t 6.0 --subject-box 0.2844,0.3222,0.1255,0.662 --event-t 6.0 --event-kind save --src-url "https://www.youtube.com/watch?v=RaS1VrfaY5w&t=82s" --notes "Sky KMI replay: Gabriel/Donnarumma contact" &
run 05 --src $R/m02.mp4 --in 1.0 --out 5.5 --subject-t 3.5 --subject-box 0.2656,0.30,0.4161,0.6898 --event-t 1.7 --event-kind goal --zoom-punch 1.25 --src-url "https://www.youtube.com/watch?v=MbXVuIurTWw&t=73s" --notes "Timber goal 83' and celebration" &
run 06 --src $R/m06.mp4 --in 3.0 --out 8.0 --subject-t 5.0 --subject-box 0.13,0.30,0.25,0.70 --event-t 5.0 --event-kind strike --src-url "https://www.youtube.com/watch?v=RaS1VrfaY5w&t=109s" --notes "Sky KMI replay close-up: ball on Gyokeres arm" &
wait
run 07 --src $R/m07.mp4 --in 2.0 --out 5.0 --subject-t 3.0 --subject-box 0.3344,0.25,0.413,0.7398 --slowmo 2.0:5.0:0.62 --src-url "https://www.youtube.com/watch?v=MbXVuIurTWw&t=114s" --notes "Referee waves play on after VAR check" &
run 08 --src $R/m08.mp4 --in 3.5 --out 10.5 --subject-t 5.0 --subject-box 0.1875,0.1056,0.5224,0.8898 --event-kind talk --src-url "https://www.youtube.com/watch?v=7zRUaI5VwuA&t=237s" --notes "Maresca: wait for the apology (Sky Sports interview)" &
run 09 --src $R/m09.mp4 --in 0.4 --out 6.8 --subject-t 2.0 --subject-box 0.1938,0.2056,0.3411,0.7843 --src-url "https://www.youtube.com/watch?v=lhQX4Eupap8&t=574s" --notes "Arteta at full time" &
run 10 --src $R/m10.mp4 --in 4.3 --out 7.0 --subject-t 5.5 --subject-box 0.2,0.1222,0.4568,0.8731 --slowmo 4.3:7.0:0.46 --src-url "https://www.youtube.com/watch?v=ScqFiWWWL2w&t=540s" --notes "Gyokeres back of shirt pre-corner" &
wait

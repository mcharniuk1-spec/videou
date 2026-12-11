#!/bin/bash
cd "<VIDEO_OPS>/research/football100"
W=v15/work/v15_06; R=$W/raw
run(){ id=$1; shift; python3 v13/tools/prep_clip.py --out-file $W/clips/$id.mp4 --json $W/clips/$id.json --blur 1.0 --grade subtle "$@" > $W/logs/clip_$id.log 2>&1; echo "$id rc=$?"; }
run 01 --src $R/m01.mp4 --in 2.0 --out 10.5 --subject-t 7.8 --subject-box 0.3719,0.3278,0.1755,0.6065 --slowmo 3.0:6.0:0.5 --event-kind goal --src-url "https://www.youtube.com/watch?v=UuhKu0ikRoE&t=107s" --notes "Sainz winner 89 wide + Porto celebration, Liverpool FC highlights" &
run 02 --src $R/m02.mp4 --in 4.8 --out 11.4 --subject-t 10.0 --subject-box 0.225,0.2556,0.4193,0.7398 --waypoints "6.0:0.45,0.40,0.13,0.40" --event-t 6.7 --event-kind goal --zoom-punch 1.2 --src-url "https://www.youtube.com/watch?v=AUzZRVcHmsw&t=1825s" --notes "Wirtz opener 60 and celebration, UEFA goals compilation" &
run 03 --src $R/m03.mp4 --in 3.0 --out 9.0 --subject-t 5.0 --subject-box 0.3781,0.1722,0.2536,0.8176 --slowmo 3.0:9.0:0.85 --event-kind celebration --src-url "https://www.youtube.com/watch?v=UuhKu0ikRoE&t=53s" --notes "Wirtz celebrates opener at touchline (no Kop crowd shot in official sources)" &
wait
run 04 --src $R/m04.mp4 --in 1.5 --out 9.5 --subject-t 9.2 --subject-box 0.1375,0.1056,0.7474,0.8843 --waypoints "3.5:0.5998,0.2996,0.1003,0.4018" --slowmo 3.0:5.5:0.7 --event-kind strike --src-url "https://www.youtube.com/watch?v=AUzZRVcHmsw&t=1864s" --notes "Pepe 80 shot deflects off Nyoni (replay), then Pepe celebrates" &
run 05 --src $R/m05.mp4 --in 7.3 --out 10.6 --subject-t 8.5 --subject-box 0.3688,0.3278,0.1661,0.662 --slowmo 7.3:10.6:0.72 --src-url "https://www.youtube.com/watch?v=oZpDc9HzvLk&t=553s" --notes "Porto substitute at touchline in green bib, identity unverified" &
run 06 --src $R/m06.mp4 --in 2.5 --out 7.5 --subject-t 3.5 --subject-box 0.5563,0.0111,0.2443,0.7454 --event-t 3.7 --event-kind strike --zoom-punch 1.2 --slowmo 3.3:4.5:0.6 --src-url "https://www.youtube.com/watch?v=AUzZRVcHmsw&t=1901s" --notes "Borja Sainz 17 strike 89 (UEFA caption BORJA SAINZ)" &
wait
run 07 --src $R/m07.mp4 --in 1.0 --out 6.0 --subject-t 3.0 --subject-box 0.2969,0.3444,0.2818,0.6509 --src-url "https://www.youtube.com/watch?v=oZpDc9HzvLk&t=597s" --notes "Porto away end celebrating (FC Porto vlog)" &
run 08 --src $R/m08.mp4 --in 4.4 --out 10.6 --subject-t 7.0 --subject-box 0.42,0.30,0.16,0.55 --slowmo 4.4:10.6:0.75 --src-url "https://www.youtube.com/watch?v=oZpDc9HzvLk&t=716s" --notes "Porto players and staff gather at full time (FC Porto vlog)" &
run 09 --src $R/m09.mp4 --in 3.8 --out 10.8 --subject-t 8.0 --subject-box 0.3063,0.1278,0.4318,0.8176 --event-kind talk --src-url "https://www.youtube.com/watch?v=6Gd3RfzSkJc&t=5s" --notes "Iraola head in hand, post-match press conference" &
wait

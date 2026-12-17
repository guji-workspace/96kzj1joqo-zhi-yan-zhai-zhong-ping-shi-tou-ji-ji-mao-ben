set -e
cd /home/user/work/v4
CAL="8 15 22 27 33 40 47 53 59 66 72 78"
python3 -W ignore ocr_pages.py "/home/user/work/jp2/hongloumeng-jimao_jp2/hongloumeng-jimao_{:04d}.jp2" v6a_cal $CAL
CENS=$(for p in $CAL; do echo -n "$p:$((16+(p-8)/2)),"; done)
OUT=cal_match.json LO=3 HI=76 WIN=4 CENS=$CENS python3 -W ignore match_tz.py $CAL
python3 -W ignore cal_prep.py
python3 -W ignore ocr_pages.py "/home/user/work/clr_cal/{:03d}.png" v6c_cal $CAL
echo CALDONE

F=$(../.venv/Scripts/python -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())"); BT="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"
ls work/full2/*.mp4 | grep -v part | sed "s#work/full2/#file '#;s#\$#'#" > work/full2/list.txt
"$F" -y -v error -f concat -safe 0 -i work/full2/list.txt -i work/score.wav -map 0:v -map 1:a -r 60 -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p $BT -af volume=-2dB -c:a aac -b:a 320k EVOLUTION_CUT_V2_1080p60.mp4
for p in 1 2; do if [ $p = 1 ]; then O="-an -f null -"; else O="$BT -af volume=-2dB -c:a aac -b:a 160k -map 0:v -map 1:a EVOLUTION_CUT_V2_phone_720p60.mp4"; fi; "$F" -y -v error -i EVOLUTION_CUT_V2_1080p60.mp4 -i work/score.wav -vf scale=1280:720:flags=lanczos -c:v libx264 -preset medium -b:v 1690k -maxrate 6M -bufsize 10M -pix_fmt yuv420p -pass $p -passlogfile work/pl2 $O; done
ls -la *.mp4; date +%T

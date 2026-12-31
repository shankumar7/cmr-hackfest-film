# join.sh PICTURES OUT CRF [options] : SOUND: the film whose sound is copied, untouched
p=$1; o=$2; c=$3; shift 3; ffmpeg -v error -y -framerate 30 -i $p/%05d.png -i "$SOUND" -map 0:v -map 1:a -c:a copy -c:v libx264 -preset slow -crf $c -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$@" $o

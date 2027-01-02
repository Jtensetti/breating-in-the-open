set -eu
for dir in v o; do
    test -s "$dir/079.png"
done
ffmpeg -v error -y -framerate 20 -i v/%03d.png -framerate 20 -i o/%03d.png \
    -filter_complex "[0:v][1:v]hstack=inputs=2,format=yuv444p,hqdn3d=3:2:4:3,format=yuv420p[v]" \
    -map "[v]" -an -frames:v 80 -c:v libx264 -preset medium -crf 16 -movflags +faststart Veyr-Motion.mp4

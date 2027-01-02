#!/bin/bash
# Contact sheet from Blender QC frames. ImageMagick 6 and Cormorant Garamond Bold.
set -eu
frames=$1
items=(Pibble:key3 Whifflet:key1 Mosswick:key1 Gallopenny:rest Brindlehorn:key1 Bellowram:key1
       Copperjaw:key0 Gullump:key1 Drellak:key1 Snowmantle:key1 Orrumbel:key1 Skerrick:key1
       Ferryback:key0 Duneskip:key2 Siltwhale:key1 Wickmoth:key0 CradleRay:key1 Vaskyr:key1
       Stifling:key0 Knellworm:key1 Orrek:key2)
args=()
for item in "${items[@]}"; do
    name=${item%:*}
    pose=${item#*:}
    args+=(-label "$name" "$frames/$name-$pose.png")
done
montage -font 'Cormorant-Garamond-Bold' -pointsize 31 -fill '#33261d' \
        -background '#eee4cf' "${args[@]}" -alpha remove -alpha off \
        -tile 3x7 -geometry 340x310+8+14 -quality 91 studies.jpg

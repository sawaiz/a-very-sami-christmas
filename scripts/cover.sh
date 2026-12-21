#!/bin/bash
# Lay out the photographed sleeve from the original iPhone image on macOS.
set -eu
cd "$(dirname "$0")/.."
root=$PWD
tmp=$(mktemp -d)
trap 'rm -f "$tmp"/*.png "$tmp"/cover.jpg && rmdir "$tmp"' EXIT
cd "$tmp"
magick "$root/source/IMG_4231.HEIC" -auto-orient \
  -profile "/System/Library/ColorSync/Profiles/sRGB Profile.icc" -strip -depth 8 photo.png
fonts=/System/Library/Fonts/Supplemental
cream='#ffedc8'
gold='#ffbf65'
teal='#062f32'
label(){
 magick -background none -fill "$2" -font "$fonts/$3" -pointsize 410 -kerning "$4" -gravity center -size 6300x800 xc:none -annotate +0+0 "$5" -trim +repage -resize "${6}x" "$1.png"
}
label christmas "$cream" 'Brush Script.ttf' 0 'Christmas' 1450
label artist "$gold" 'Arial Bold.ttf' 75 'SAMANTHA BANK' 1170
label av "$cream" 'Brush Script.ttf' 0 'A Very' 620
label sami "$cream" 'Brush Script.ttf' 0 'Sami' 840
magick -size 1100x1050 xc:none av.png -geometry +210+20 -composite sami.png -geometry +120+235 -composite \( christmas.png -resize 1060x \) -geometry +20+610 -composite -trim +repage -background none -rotate -7 script.png
magick -size 300x380 xc:none -fill '#ffbf65' -draw "path 'M150,0 C158,164 169,180 300,190 C169,197 158,211 150,380 C142,211 131,197 0,190 C131,180 142,164 150,0 Z'" star.png
magick photo.png -crop 1850x2550+0+15 +repage -resize x2100 -modulate 103,93,100 -background "$teal" -extent 2100x2100 \
 \( -size 2100x2100 xc:black -fill white -draw 'polygon 1010,0 2100,0 2100,2100 1380,2100 1330,1770 1110,1450 1070,1190 1010,570' -resize 210x210 -blur 0x8 -level 3%,92% -resize 2100x2100 -alpha off \) \
 \( -size 2100x2100 xc:"$teal" \) +swap -composite \
 \( script.png -resize 1005x \) -gravity East -geometry +147-125 -composite \
 \( artist.png -resize 763x \) -gravity East -geometry +130+493 -composite \
 -gravity Northwest \( star.png -resize 132x \) -geometry +1530+195 -composite \
 \( star.png -resize 50x \) -geometry +1700+315 -composite \
 \( star.png -resize 105x \) -geometry +1840+555 -composite \
 \( star.png -resize 75x \) -geometry +1080+520 -composite \
 \( star.png -resize 100x \) -geometry +1520+1690 -composite \
 \( star.png -resize 48x \) -geometry +1690+1820 -composite \
 -depth 8 -strip cover.png
magick cover.png -resize 1500x1500 -strip -sampling-factor 4:2:0 -quality 91 cover.jpg
cp cover.png "$root/artwork/cover.png"
cp cover.jpg "$root/docs/album/cover.jpg"

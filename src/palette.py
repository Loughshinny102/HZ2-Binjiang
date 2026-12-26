"""sRGB swatches, roughness, metallic, optional real-world texture and extent in metres."""
from math import *
P={}
def add(rows):
    for ln in rows.splitlines():
        if not ln.strip():continue
        k,c,r,f,*more=ln.split()
        P[k]=(c,float(r),float(f),*( (more[0],float(more[1]),float(more[2])) if more else (None,1,0)))
add("""
brick be7156 .75 0 brick_wall_11 3.55 .52
brickD 9d5141 .72 0 brick_wall_11 3.55 .6
brickL d28f72 .74 0 brick_wall_11 3.55 .42
brickP c58569 .75 0 brick_wall_09 2.58 .54
brickCool a0503a .73 0 brick_wall_09 2.58 .52
limestone d7cbb9 .53 0 granular_concrete 2.8 .21
stoneCap e1d8ca .48 0 granular_concrete 2.5 .12
stone 958b83 .7 0 concrete_floor_02 2.7 .16
soffit bbb09e .65 0
plaster e3dcd1 .66 0
westBrick 9f7d68 .735 0 brick_wall_11 2.761 .365
pier c6b4a2 .63 0 granular_concrete 1.95 .19
timber 7f593f .54 0
chestnut 99512f .59 0
umbrella b62f41 .793 0
flat 746e6a .71 0 concrete_floor_02 4.2 .41
steps b9b0a8 .52 0 granular_concrete 1.47 .16
bridgeGranite 998f88 .652 .015 granular_concrete 1.43 .327
bridgeRock 7a736d .712 .008 concrete_floor_02 1.9 .52
bridgePale b1aba3 .652 .013 granular_concrete 1.24 .36
bridgeMark 24565d .51 .024
bridgeInk 463e33 .681 .023
shoreRock 918c85 .68 .01 concrete_floor_02 1.21 .65
nickel e2e2df .081 .979
archstone b4afa9 .63 0 granular_concrete 1.57 .39
bleacher 85939a .72 0 granular_concrete 1.94 .29
joint 584c42 .89 0
concrete a49f98 .72 0 granular_concrete 2.61 .18
granite d5c4b2 .38 .045 granular_concrete .82 .26
grout 8c7a69 .71 .02
redstone 825348 .34 .07 granular_concrete 1.61 .21
offwhite ece3db .63 0
brickwalk a26b5a .66 0 brick_wall_09 2.35 .4
piazza aba69f .46 0 granite_tile_03 1.82 .32
paving a79f97 .52 0 granite_tile_03 2.42 .5
apron c0ad97 .48 0 granite_tile_03 2.25 .24
flagRed ea1820 .64 0
flagGold ffe539 .58 0
flagIvory f5e9cd .68 0
flagPine 0b6142 .65 0
path b2a28a .75 0 concrete_pavement_02 1.66 .55
stonePath 7b7065 .64 0 concrete_pavement_02 1.94 .67
darkPave 948e86 .47 0 granite_tile_03 1.83 .46
walk c1b0a0 .59 0 granite_tile_03 2.5 .51
road 89847d .75 0 granular_concrete 3.52 .52
bayPave 3c3b3d .825 0 clean_asphalt 2.43 .45
cityroad 49464a .83 0 clean_asphalt 5.1 .53
white ebebdf .53 .02
yellow d5ae48 .5 .04
seal 983626 .74 .05
charcoal 32312d .38 .4
inside 262322 .88 0
frame d1ccbf .3 .37
darkmetal 283235 .29 .57
frameCu a2684d .34 .47
zinc 969d9d .43 .58
gun 535957 .32 .47
iron 212928 .32 .42
silver c3c7c5 .28 .64
teal 295653 .29 .47
louver 365049 .58 .23
mottoStone c48b62 .34 .072 granular_concrete .727 .32
balconyMesh 295643 .56 .18 leafy_grass 1.73 .47
copper 12584c .30 .47
scriptPaint 13705c .33 .16
ink 242b2c .35 .28
mirror e3e8f1 .166 .918
gold d9ac5b .33 .54
bronze 53473a .43 .73
patina 596168 .425 .594
bellType 66727f .336 .61
aged 475054 .49 .68
orange f26819 .49 .19
ac c2c1b6 .52 .1
acdark 858481 .54 .19
glaze 294354 .119 .55
glassTint 1f4852 .127 .56
glassSky 516a76 .133 .58
glass 334045 .165 .29
glass2 474a48 .176 .29
glass3 283033 .17 .31
clearblue 658ca4 .081 .06
linen 928878 .42 .12
blind 60594c .41 .1
curtain 7d7d75 .3 .14
awning 8f4133 .38 .18
light fff0d2 .29 0
roof 564e46 .62 .04 grey_roof_01 6.8 .74
roofedge 514f4c .43 .22
roofblue 647f8a .46 .29
canopy e2d3c0 .62 0
canopyF c2beb1 .405 .39
canvasRim d4cbb9 .555 .16
canvasSeam bba88e .692 .04
courtFence 203333 .526 .38
slate 403f3d .58 .1
solar 233b52 .17 .45
screen 183946 .23 .34
ledJade 287573 .53 0
ledPeak 38607a .52 0
ledHill 263a47 .53 0
ledMoon f4cd82 .49 0
ledScroll c7d6cf .4 0
ledMist 819e99 .5 0
ledInk 121c2d .5 0
numberOlive 91ae5d .48 .037
numberRed d06976 .41 .039
greenSign 155042 .46 .1
banner a93b27 .6 .01
grass 718240 .82 0 leafy_grass 3.67 .4
turf 637435 .82 0 leafy_grass 3.13 .35
field 5e733b .8 0 leafy_grass 3.53 .45
field2 63793c .8 0 leafy_grass 3.64 .31
run 8b3734 .73 0 asphalt_track 2.30 .64
trackPaint c8c4b7 .812 .01 asphalt_track 2.3 .335
drainSlot 403b34 .453 .217
vaultPanel ddded8 .445 .33
roofLine b6b6ad .445 .32
standLining 6c7278 .465 .28
court 506d56 .72 0 asphalt_track 1.8 .48
courtR 9a4c3f .72 0 asphalt_track 1.7 .44
punched 939296 .5 .30
frieze b7b6b6 .471 .31
seaWall 528993 .57 .18 concrete_wall_004 3.9 .23
ruleWall 90afad .75 0
sportgreen 087352 .32 .25
sand d3bc97 .81 0 granular_concrete .92 .31
soil 564132 .86 0 concrete_floor_02 1.56 .52
poolstone 343b37 .19 .25 granite_tile_03 1.62 .18
water 314032 .079 .1
lake 243b34 .095 .12
stream 9db9c1 .042 .17
jet cfe9ef .134 .06
foam c6dce0 .34 .07
rock 967957 .71 0 concrete_floor_02 1.45 .8
caprock 928d88 .62 0 concrete_floor_02 1.16 .85
rust 694537 .52 0 bark_platanus 1.4 .88
boulder 886451 .624 .043 concrete_floor_02 1.09 .88
bark 4e4230 .81 0 bark_platanus 1.65 .71
barkWhite d6cfc0 .67 0 bark_platanus 1.8 .35
leaf 42602c .61 0
leaf2 638038 .59 0
leaf3 859347 .61 0
leaf4 374d29 .61 0
leaf5 b2843e .62 0
leaf6 a55030 .57 0
willow 84944d .62 0
bamboo 617a36 .63 0
lilypad 47632d .31 0
lilyolive 638140 .345 0
lilygreen 306449 .37 0
lilypale 799c5b .36 0
lilyvein 829856 .427 0
lilyrose c0356a .515 0
lilycoral ea6d99 .48 0
lilypink f6a9be .519 0
lilycream fff2ea .56 0
pollen ffc943 .592 0
dew cfeeea .035 .13
petal d92d52 .6 0
petal2 e38087 .59 0
petal3 f0b43f .58 0
petal4 dcded1 .61 0
petal5 886893 .65 0
stem 83903a .61 0
tower 707c84 .41 .22
city c5b5a6 .6 .08
city2 98908a .64 .01
city3 d6cabc .52 .04
cityDark 59595c .46 .16
citywin 4f6071 .235 .37
citylite 81929f .23 .31
cityglass 425669 .22 .39
urban a09b90 .8 0
plains 878876 .88 0
river 618584 .218 .14
blueWall 386688 .23 .51
blueLite 7090a4 .31 .36
ever 385848 .79 0
fern 546539 .75 0
haze 86978b .92 0
hill 566951 .91 0
walnut 553c31 .56 0
cedar 795741 .55 0
ledger 417694 .45 .04
azureCase 85cadd .34 .13
shellIvory e7e5d9 .36 .05
clearCase b2e5eb .082 .025
pageLamp cff5ff .32 0
redLamp f03d27 .34 .17
screen 5c91ce .25 .14
binBlack 333237 .38 .04
bone e6decb .43 .02
""")
def srgb(c):
    return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
def linear(rgb):
    return tuple((v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4) for v in rgb)
def color(k):return linear(srgb(P[k][0]))

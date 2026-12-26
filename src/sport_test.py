from entry import *
from sports import *
rand.seed(22)
field();sportsroof();gym();swim();newtower()
admin();teaching();gate();pool()
part('TEST','ground')
slab(0,0,.0,780,780,'grass')
slab(93,160,.016,126,6,'road')
slab(115,183,.018,7,84,'road')
slab(160,195,.019,96,5.5,'road')
for x,y in [(61,y)for y in range(63,159,9)]+[(223+rand.random()*14,y) for y in range(66,148,7)]+[(x,9.5)for x in range(36,260,7)]:
    plant('tree',x,y,rand.uniform(9,17),rand.uniform(8,13))
camera('ball','拱顶球场',(83,149,2),(85.5,77,2),16,.148,'sky',-53,-.15)
camera('field','田径场',(135,52,1.74),(152,196,1.74),30,.14,'sky',-43,-.08)
camera('high','田径场鸟瞰',(167,-84,137),(165,101,0),32,.0,'sky',-47,-.16)
camera('stand','司令台',(129,67,1.75),(120,107,1.75),16,.106,'sky',-30,-.07)
save('sport')

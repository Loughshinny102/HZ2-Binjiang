from entry import *
from garden import *
rand.seed(415)
admin();teaching();labs();theatre();residences();pond()
part(GARDEN,'临时地形')
slab(0,4,.014,800,800,'grass')
for x,y,h,w,t in [(-70.2,94,9,8,'willow'),(-52,94,9,8,'willow'),(-58,108,6,7,'cherry'),(-66.5,108,7,8,'cherry'),(-80,100,10,10,'cam2'),(-87,78,13,12,'tree'),(-72,65,16,14,'cam0'),(-55,56,13,11,'cam1'),(-46,88,11,10,'oak'),(-45,99,14,8,'platanus'),(-70,110,11,8,'bamboo')]:
    plant(t,x,y,h,w)
for i in range(70):
    u=rand.uniform(-83,-43);v=rand.uniform(82,119)
    if not lake.buffer(.38).contains(Point(u,v)):plant(rand.choice(['privet','twig','hedge','redtip']),u,v,rand.uniform(.64,1.8),rand.uniform(1.5,4.5),.08)
for x,y in [(31,130),(19,129),(11,127),(10,118),(29,116)]:
    plant('bamboo',x,y,4.8,3.74)
camera('pond','淳佑桥',(-66.7,85.9,1.48),(-60.7,97.8,1.78),24,.080,'sky',-64,.11)
camera('spring','淳佑桥',(-68.2,83.36,1.83),(-60.7,97.8,1.82),32,.067,'warm',-21,-.18)
camera('bell','赤子广场',(29.88,122.08,1.6),(-17.15,122.17,1.6),19,.157,'sky',-44,.13)
camera('bird','花园',(-93,44,57),(-61,101,3),34,.11,'sky',-46,-.11)
save('garden')

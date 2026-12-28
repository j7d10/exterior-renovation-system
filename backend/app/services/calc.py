import math

def M(i,name,cat,unit,cov,rate,lab,waste,color,desc,**k):
    return dict(id=i,name=name,category=cat,unit=unit,coverage=cov,rate=rate,labour=lab,wastage=waste,color=color,description=desc,coats=k.get("coats",1),tile_w=2,tile_h=2)

MATERIALS=[
 M("paint","Exterior Paint","Paint","litre",100,350,20,10,"#e3cfa8","Weatherproof paint",coats=2),
 M("stone","Stone Cladding","Stone Cladding","sq ft",1,180,50,10,"#8d8174","Natural-look stone"),
 M("tile","Wall Tiles","Tiles","sq ft",1,120,40,10,"#b5654a","Exterior wall tiles"),
 M("texture","Texture Finish","Texture Finish","sq ft",1,90,30,10,"#9a9ca3","Textured coating"),
 M("panel","Decorative Panels","Panels","sq ft",1,220,60,8,"#6b4730","Exterior panels"),
 M("glass","Glass Railing","Glass Railing","running ft",1,1200,120,0,"#9fd3e0","Tempered glass"),
 M("metal","Metal Railing","Metal Railing","running ft",1,700,100,0,"#2f3138","Powder-coated metal"),
]

def quantity(m,amount):
    w=1+m["wastage"]/100
    if m["category"]=="Tiles":
        tile=m["tile_w"]*m["tile_h"]; base=amount/tile
        final=math.ceil(round(base*w,6))
        return dict(base=round(base,2),waste=round(final-base,2),final=final,unit="tiles",cost=round(final*tile*m["rate"],2))
    base=amount*(m["coats"] if m["unit"]=="litre" else 1)/(1 if m["unit"]=="running ft" else m["coverage"])
    final=round(base*w,2)
    return dict(base=round(base,2),waste=round(final-base,2),final=final,unit=m["unit"],cost=round(final*m["rate"],2))

def line(m,amount):
    q=quantity(m,amount); labour=round(amount*m["labour"],2)
    return dict(q,material_cost=q["cost"],labour_cost=labour,total=round(q["cost"]+labour,2))

INFO={"paint":"Suits plastered walls. Durability: medium. Upkeep: periodic repainting.",
"stone":"Suits solid walls and pillars. Durability: high. Upkeep: wash and reseal.",
"tile":"Suits flat, sound walls. Durability: high. Upkeep: check grout.",
"texture":"Hides small plaster flaws. Durability: medium to high. Upkeep: collects dust, wash.",
"panel":"Suits feature walls and gates. Durability: medium. Upkeep: wipe, check fixings.",
"glass":"Needs firm anchoring. Durability: high. Upkeep: frequent cleaning.",
"metal":"Suits balconies and stairs. Durability: high if coated. Upkeep: touch up rust."}
for m in MATERIALS: m["description"]+=". "+INFO[m["id"]]

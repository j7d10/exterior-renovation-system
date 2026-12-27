from app.services.calc import MATERIALS,quantity,line
m={x["id"]:x for x in MATERIALS}
assert quantity(m["paint"],200)["final"]==4.4
assert quantity(m["paint"],500)["final"]==11
assert quantity(m["tile"],100)["final"]==28
assert quantity(m["stone"],150)["final"]==165
assert line(dict(m["stone"],wastage=0,coverage=10,rate=200,labour=30),100)["total"]==5000
print("All calculation tests passed")

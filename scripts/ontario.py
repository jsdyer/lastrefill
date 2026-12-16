"""Municipal water and washroom layers outside the original two inventories."""
from datetime import datetime, timezone
import json
from pathlib import Path
import toronto

ROOT = Path(__file__).resolve().parents[1]
H = "https://services.arcgis.com/rYz782eMbySr2srL/arcgis/rest/services/"
HF = H + "Drinking_Fountains_Layer_Test/FeatureServer/0"
HW = H + "Park_Washrooms/FeatureServer/46"
HB = H + "City_Boundary/FeatureServer/13"
OF = "https://maps.ottawa.ca/arcgis/rest/services/Miscellaneous/MapServer/0"
OB = "https://services.arcgis.com/G6F8XLCl5KtAlZ2G/arcgis/rest/services/Wards_2022_2026/FeatureServer/0"


def day(ms):
    return datetime.fromtimestamp(ms/1000, timezone.utc).date().isoformat()


def layer(url, minimum):
    meta = toronto.read(url+"?f=json")
    count = toronto.read(url+"/query?where=1%3D1&returnCountOnly=true&f=json")["count"]
    export = toronto.read(url+"/query?where=1%3D1&outFields=*&outSR=4326&f=geojson")
    rows = export["features"]
    if (export.get("exceededTransferLimit") or len(rows)!=count or count<minimum
            or len({r["properties"]["OBJECTID"] for r in rows})!=count):
        raise ValueError("Review incomplete municipal export "+url)
    # Ottawa's fountain service has row edit dates but no layer edit timestamp.
    edited = (max(r["properties"]["LAST_EDITED_DATE"] for r in rows if r["properties"]["LAST_EDITED_DATE"])
              if url==OF else meta["editingInfo"]["dataLastEditDate"])
    return rows, day(edited)


def point(row, city):
    g = row["geometry"]
    if g["type"]=="MultiPoint" and len(g["coordinates"])==1:
        x,y = g["coordinates"][0]
    elif g["type"]=="Point":
        x,y = g["coordinates"]
    else:
        raise ValueError("Expected a single facility point")
    west,south,east,north = {"ottawa":(-76.5,44.8,-75,45.7),"hamilton":(-80.4,42.9,-79.5,43.6),
                             "toronto":(-80,43,-79,44)}[city]
    if not (west<x<east and south<y<north):
        raise ValueError("Facility outside expected area")
    return [round(x,6),round(y,6)]


def join(*parts):
    return " · ".join(str(x).strip() for x in parts if x and str(x).strip() not in ("","None"))


def hamilton_point(row, water):
    p = row["properties"]
    common = dict(id=str(p["OBJECTID"]),xy=point(row,"hamilton"))
    if water:
        return dict(**common,kind="Fountain",name=p["PARK_NAME"] or "Municipal fountain",location=p["ADDRESS"],
                    bottle=p["BOTTLE_FILLER"]=="Yes",note=join(p["FOUNTAIN_STYLE"],p["MOUNT_TYPE"],
                    "Bottle filler · "+(p["BOTTLE_FILLER"] or "unspecified"),
                    "Dog bowl · "+(p["DOG_BOWL"] or "unspecified")))
    return dict(**common,kind="Washroom",name=p["LOCATION"] or "Park washroom",location=p["PARK_ADDRESS"],
                note=join(p["WASHROOM_TYPE"],p["CATEGORY"],"AODA accessibility · "+(p["AODA_ACCESSIBILITY"] or "unspecified")))


def ottawa_point(row):
    p = row["properties"]
    if p["OPEN_YEAR_ROUND"] not in ("Yes","No",None):
        raise ValueError("Review Ottawa season")
    return dict(id=str(p["OBJECTID"]),xy=point(row,"ottawa"),kind="Fountain",name=p["BUILDING_NAME"],
                location=p["ADDRESS"],season="Year-round" if p["OPEN_YEAR_ROUND"]=="Yes" else p["OPEN_SEASON"],
                outdoor=p["INSIDE_OUTSIDE"]=="Outside",note=join(p["INSIDE_OUTSIDE"],p["HOURS_OF_OPERATION"],
                "Listed closures · "+p["CLOSURES"] if p["CLOSURES"] else None,
                "Record edited "+day(p["LAST_EDITED_DATE"]) if p["LAST_EDITED_DATE"] else None))


def toronto_washroom(row):
    p = row["properties"]
    return dict(kind="Washroom",id=toronto.asset_id(p),xy=point(row,"toronto"),
                name=toronto.clean(p["ALTERNATIVE_NAME"]) or p["LOCATION"],location=toronto.clean(p["ADDRESS"]),
                note=join(p["TYPE"],p["ACCESSIBLE_FEATURES"],p["HOURS"],toronto.STATUS[str(p["Status"])],
                          (p["PostedDate"] or "")[:10],p["Reason"],p["Comments"],p["LOCATION_DETAILS"]))


def collect():
    hf,fd=layer(HF,100)
    hw,wd=layer(HW,40)
    hb,bd=layer(HB,1)
    g=hb[0]["geometry"]
    if len(hb)!=1 or g["type"]!="Polygon" or len(g["coordinates"])!=1:
        raise ValueError("Review Hamilton outline")
    h=dict(dates=dict(fountains=fd,washrooms=wd,boundary=bd),
           boundary=[[round(x,6),round(y,6)] for x,y in g["coordinates"][0]],
           facilities=[hamilton_point(r,True) for r in hf]+[hamilton_point(r,False) for r in hw],
           route=[[-79.874,43.267],[-79.865,43.276]])
    of,fd=layer(OF,70)
    wards,bd=layer(OB,24)
    if len(wards)!=24:
        raise ValueError("Review Ottawa ward count")
    for row in wards:
        g=row["geometry"]
        if g["type"]=="Polygon":
            g.update(type="MultiPolygon",coordinates=[g["coordinates"]])
    o=dict(dates=dict(latest_fountain_edit=fd,boundary=bd),boundary=toronto.outline(wards),
           facilities=[ottawa_point(r) for r in of],route=[[-75.6894,45.412],[-75.6902,45.424]])
    tw,wd=toronto.export("washroom-facilities","Washroom Facilities")
    if len(tw)<200:
        raise ValueError("Review Toronto washroom inventory")
    washrooms = [toronto_washroom(r) for r in tw]
    toronto.check_assets(washrooms)
    result={"hamilton":h,"ottawa":o,"toronto-washrooms":dict(dates=dict(washrooms=wd),facilities=washrooms)}
    for data in result.values():
        if "boundary" in data and data["boundary"][0]!=data["boundary"][-1]:
            raise ValueError("Open municipal boundary")
        data.update(retrieved=datetime.now(timezone.utc).date().isoformat(),
                    fountains=sum(p["kind"]=="Fountain" for p in data["facilities"]),
                    washrooms=sum(p["kind"]=="Washroom" for p in data["facilities"]))
    return result


def publish(layers):
    for name,data in layers.items():
        path=ROOT/"web"/(name+".json")
        tmp=path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")
        tmp.replace(path)


if __name__=="__main__":
    publish(collect())

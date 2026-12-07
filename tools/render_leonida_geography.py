"""One-off asset preparation (Pillow); the production build uses stdlib only.

Use a local checkout of Open GTA 6 Map at the revision below. No poster,
game screenshots, upstream icons or upstream map tile pixels are copied.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import subprocess

from PIL import Image, ImageDraw

REV = "912310a6f6d29a2c3e7480da03c0372f0767b1e3"
UPSTREAM = "https://github.com/fbritoferreira/gta6"
X0, Y0, W, H = 194, 198, 416, 584
SCALE = 5
NAMES = {
    "vice-city": ("Vice City", None), "port-gellhorn": ("Port Gellhorn", None),
    "ambrosia": ("Ambrosia", None), "leonida-keys": ("landmark-020", (46, 28)),
    "grassrivers": ("landmark-019", (29, 27)), "mount-kalaga": ("landmark-008", (40, 35)),
}
LICENSE = "https://creativecommons.org/licenses/by/4.0/"


def read(repo, name):
    return json.loads(subprocess.check_output(
        ["git","-C",str(repo),"show",f"{REV}:public/data/{name}.json"]
    ))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def hull(points):
    ps = sorted(set(points))
    def half(items):
        result = []
        for p in items:
            while len(result)>1:
                a,b=result[-2:]
                if (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])>0:
                    break
                result.pop()
            result.append(p)
        return result[:-1]
    return half(ps)+half(reversed(ps))


def render(repo, root):
    image = Image.new("RGB",(W*SCALE,H*SCALE),"#172b42")
    draw=ImageDraw.Draw(image)
    def xy(p):
        return ((p[0]-X0)*SCALE,(p[1]-Y0)*SCALE)
    def local(p):
        return (round(p[0]-X0),round(p[1]-Y0))
    for poly in read(repo,"land"):
        for i,ring in enumerate(poly):
            draw.polygon([xy(p) for p in ring],fill="#435c54" if not i else "#1c3851",
                         outline="#7f9d83" if not i else "#638580",width=2)
    order={"minor":0,"street":1,"main":2,"highway":3}
    style=(("#78968a",2),("#adc6ad",3),("#dad7b2",5),("#f3ca87",7))
    roads=read(repo,"roads")["features"]
    for entry in sorted(roads,key=lambda r:order.get(r["properties"].get("kind"),0)):
        geo=entry["geometry"]
        color,width=style[order.get(entry["properties"].get("kind"),0)]
        lines=[geo["coordinates"]] if geo["type"]=="LineString" else geo["coordinates"]
        for line in lines:
            if len(line)>1:
                draw.line([xy(p) for p in line],fill=color,width=width,joint="curve")
    folder=root/"site/assets/maps"
    folder.mkdir(parents=True,exist_ok=True)
    name="leonida-geografia-912310a"
    detail=folder/(name+".webp")
    preview=folder/(name+"-anteprima.webp")
    image.save(detail,quality=84,method=6)
    image.resize((W,H),Image.Resampling.LANCZOS).save(preview,quality=83,method=6)
    places={p["id"]:p for p in read(repo,"locations")}
    districts={p["name"]:p for p in read(repo,"districts")}
    area={}
    for key,(source,padding) in NAMES.items():
        if padding:
            entry=places[source]
            x,y=entry["x"],entry["y"]
            rx,ry=padding
            # A broad viewing window around the source's named feature,
            # never a boundary, nor a pin marking the photograph.
            raw=[(x-rx*.75,y-ry),(x+rx*.75,y-ry),(x+rx,y-ry*.55),(x+rx,y+ry*.55),
                 (x+rx*.75,y+ry),(x-rx*.75,y+ry),(x-rx,y+ry*.55),(x-rx,y-ry*.55)]
            points=[local(p) for p in raw]
            evidence=f"https://fbritoferreira.github.io/gta6/l/{source}/"
        else:
            d=districts[source]
            points=hull(local(p) for ring in d["rings"] for p in ring)
            evidence=f"{UPSTREAM}/blob/{REV}/public/data/districts.json"
        if len(points)>32 or any(not(0<=x<=W and 0<=y<=H) for x,y in points):
            raise ValueError(f"Outside the reviewed editing frame: {key}")
        area[key]={"shape":points,"evidence_url":evidence}
    def asset(path):
        return {"path":"assets/maps/"+path.name,"sha256":sha256(path.read_bytes()).hexdigest()}
    registry={"schema":"gta6-native-map-assets-v1","approved":[{
        "id":"leonida-geografia",**asset(detail),"license":"CC-BY-4.0",
        "source_url":f"{UPSTREAM}/tree/{REV}",
        "rights_url":LICENSE,"credit":"Open GTA 6 Map (fbritoferreira e contributori)",
        "exact_places":{},"area_shapes":area,"frame":[W,H],"preview":asset(preview),
        "changes":"Costa e strade ridisegnate con la nostra grafica; zone evidenziate a scopo orientativo.",
    }]}
    path=root/"data/article_map_assets_v1.json"
    if path.exists():
        existing=json.loads(path.read_text(encoding="utf-8"))
        registry["approved"] += [asset for asset in existing["approved"] if asset["id"]!="leonida-geografia"]
    write_json(path,registry)
    print(f"Overview {preview.stat().st_size} B, detail {detail.stat().st_size} B")


if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("upstream",type=Path)
    parser.add_argument("--root",type=Path,default=Path("."))
    args=parser.parse_args()
    render(args.upstream,args.root)

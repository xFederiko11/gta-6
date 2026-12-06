"""Reproduce the cropped Ocean Beach basemap from licensed community vector data.

Usage: python scripts/build_thompson_map.py /path/to/open-gta-map/public/data [--garage-batch | --stock-305 | --style-places]
Provenance: https://github.com/fbritoferreira/gta6 (CC BY 4.0).
Reviewed source revision: b57d65c20db2596eb33043724b7246745adc1aa3.
We crop, restyle and omit POIs, raster tiles, game art, and third-party imagery.
"""
from pathlib import Path
import json
import sys

W, H = 78, 52
OUTPUT = Path("site/assets/thompson-ocean-beach-context.svg")


def clip(points, left, top, right, bottom):
    if not points:
        return []
    for axis, edge, sign in ((0, left, 1), (0, right, -1), (1, top, 1), (1, bottom, -1)):
        result = []
        prev = points[-1]
        for cur in points:
            pin, cin = (prev[axis]-edge)*sign >= 0, (cur[axis]-edge)*sign >= 0
            if pin != cin:
                t = (edge-prev[axis])/(cur[axis]-prev[axis])
                result.append(tuple(a+t*(b-a) for a,b in zip(prev,cur)))
            if cin:
                result.append(cur)
            prev = cur
        points = result
        if not points:
            break
    return points


def render(data, *, ident="garage-011", expected=("Thompson Court Garage",564.1,498.2), width=W, height=H, offset=(47,31), compact=False):
    def read(name):
        return json.loads((data / (name+".json")).read_text(encoding="utf-8"))
    pin, = (l for l in read("locations") if l["id"]==ident)
    assert (pin["name"],pin["x"],pin["y"])==expected
    x, y = pin["x"]-offset[0], pin["y"]-offset[1]
    bounds = (x,y,x+width,y+height)

    def path(line, closed=False):
        if not line:
            return ""
        return "M"+"L".join(f"{p[0]-x:.2f} {p[1]-y:.2f}" for p in line)+("Z" if closed else "")

    def polygon(rings):
        return "".join(path(clipped,True) for ring in rings
                       if len(clipped:=clip(ring,*bounds))>=3)

    def fill(shapes, color):
        return "".join(f'<path fill="{color}" fill-rule="evenodd" d="{d}"/>'
                       for shape in shapes if (d:=polygon(shape)))

    def surfaces(layer):
        return (f["geometry"]["coordinates"] for f in read("surface")["features"]
                if f["properties"]["layer"]==layer and f["geometry"]["type"]=="Polygon")

    def roads(points):
        # Keep local segments (not all disconnected geometry of the city).
        parts=[]
        for a,b in zip(points,points[1:]):
            if (max(a[0],b[0])<x or min(a[0],b[0])>x+width
                    or max(a[1],b[1])<y or min(a[1],b[1])>y+height):
                continue
            if parts and parts[-1][-1]==a:
                parts[-1].append(b)
            else:
                parts.append([a,b])
        return "".join(path(part) for part in parts)

    features=read("roads")["features"]
    road_styles=(("minor","#45576b",".08"),("street","#aebfcb",".14"),
                 ("main","#dce4e8",".26"),("highway","#e8e9de",".31"))
    def road_paths(kind):
        return (d for f in features if f["properties"]["kind"]==kind and
                f["geometry"]["type"]=="LineString" and (d:=roads(f["geometry"]["coordinates"])))
    def road_style(color, stroke_width, paths):
        return "".join(f'<path fill="none" stroke="{color}" stroke-width="{stroke_width}" stroke-linecap="round" d="{d}"/>\n'
                       for d in paths if d)
    road_markup="".join(road_style(color,stroke_width,
                          ("".join(road_paths(kind)),) if compact else road_paths(kind))
                          for kind,color,stroke_width in road_styles)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">\n'
        '<!-- Adapted geometry: Open GTA 6 Map, fbritoferreira; CC BY 4.0. '
        'Cropped and restyled for GTA VI Italia. https://github.com/fbritoferreira/gta6 -->\n'
        f'<rect width="{width}" height="{height}" fill="#235976"/>\n'
        +fill(read("land"),"#536779")+"\n"
        +fill(surfaces("park"),"#47917e")+"\n"
        +fill(surfaces("sand"),"#dcc383")+"\n"
        +road_markup
        +'</svg>\n'
    )


if __name__=="__main__":
    data=Path(sys.argv[1])
    if '--style-places' in sys.argv[2:]:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
        from garage_orientation_v1 import STYLE_PLACES
        directory=Path('site/assets/garage-orientation')
        for slug,(ident,x,y,title,_,_),_ in STYLE_PLACES.values():
            name="Sara's Unisex Salon" if ident=="haircut-001" else "Electric Fang Tattoo"
            svg=render(data,ident=ident,expected=(name,x,y),width=64,height=42,offset=(32,21),compact=True)
            (directory/(slug+'.svg')).write_text(svg,encoding="utf-8")
    elif '--stock-305' in sys.argv[2:]:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
        from garage_orientation_v1 import STOCK_305
        ident,x,y,name,_,_=STOCK_305
        svg=render(data,ident=ident,expected=(name,x,y),width=64,height=42,offset=(32,21),compact=True)
        Path('site/assets/garage-orientation/stock-305.svg').write_text(svg,encoding="utf-8")
    elif '--garage-batch' not in sys.argv[2:]:
        OUTPUT.write_text(render(data), encoding="utf-8")
    else:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
        from garage_orientation_v1 import MAPS
        directory=Path('site/assets/garage-orientation')
        directory.mkdir(parents=True,exist_ok=True)
        for slug,(ident,x,y,title,_,_) in MAPS.items():
            name=title if slug=='domestic-timbers' else title+' Garage'
            svg=render(data,ident=ident,expected=(name,x,y),width=64,height=42,offset=(32,21),compact=True)
            (directory/(slug+'.svg')).write_text(svg,encoding='utf-8')

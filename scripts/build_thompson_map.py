"""Reproduce the cropped Ocean Beach basemap from licensed community vector data.

Usage: python scripts/build_thompson_map.py /path/to/open-gta-map/public/data
Provenance: https://github.com/fbritoferreira/gta6 (CC BY 4.0).
Reviewed source revision: b57d65c20db2596eb33043724b7246745adc1aa3.
We crop, restyle and omit POIs, raster tiles, game art, and third-party imagery.
"""
from pathlib import Path
import json
import sys

W, H = 34, 20
OUTPUT = Path("site/assets/thompson-ocean-beach-map.svg")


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


def render(data):
    def read(name):
        return json.loads((data / (name+".json")).read_text(encoding="utf-8"))
    pin, = (l for l in read("locations") if l["id"]=="garage-011")
    assert pin["name"]=="Thompson Court Garage" and [pin["x"],pin["y"]]==[564.1,498.2]
    x, y = pin["x"]-W/2, pin["y"]-H/2
    bounds = (x,y,x+W,y+H)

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
            if (max(a[0],b[0])<x or min(a[0],b[0])>x+W
                    or max(a[1],b[1])<y or min(a[1],b[1])>y+H):
                continue
            if parts and parts[-1][-1]==a:
                parts[-1].append(b)
            else:
                parts.append([a,b])
        return "".join(path(part) for part in parts)

    features=read("roads")["features"]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 34 20">\n'
        '<!-- Adapted geometry: Open GTA 6 Map, fbritoferreira; CC BY 4.0. '
        'Cropped and restyled for GTA VI Italia. https://github.com/fbritoferreira/gta6 -->\n'
        '<rect width="34" height="20" fill="#163952"/>\n'
        +fill(read("land"),"#2b3b4e")+"\n"
        +fill(surfaces("park"),"#377065")+"\n"
        +fill(surfaces("sand"),"#b49b69")+"\n"
        +''.join(
            f'<path fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" d="{d}"/>\n'
            for kind,color,width in (("minor","#45576b",".08"),("street","#70859d",".14"),
                                     ("main","#acc4d7",".21"),("highway","#acc4d7",".24"))
            for f in features if f["properties"]["kind"]==kind and
            f["geometry"]["type"]=="LineString" and (d:=roads(f["geometry"]["coordinates"])))
        +'</svg>\n'
    )


if __name__=="__main__":
    OUTPUT.write_text(render(Path(sys.argv[1])), encoding="utf-8")

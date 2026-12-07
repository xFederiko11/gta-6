"""Regenerate the two local Del Rio rasters and matching reviewed records.
Run from the site's root: python tools/render_del_rio_map.py /path/to/open-gta6-map
"""
from argparse import ArgumentParser
from pathlib import Path
from render_leonida_geography import read, REV, UPSTREAM, LICENSE
from PIL import Image,ImageDraw
from hashlib import sha256
import json
if __name__ == '__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("upstream",type=Path)
    repo=parser.parse_args().upstream
    X,Y=470,459
    W=H=21
    S=40
    img=Image.new("RGB",(W*S,H*S),"#172b42")
    draw=ImageDraw.Draw(img)
    def xy(p):return ((p[0]-X)*S,(p[1]-Y)*S)
    def local(p):return [round((p["x"]-X)*100),round((p["y"]-Y)*100)]
    for poly in read(repo,"land"):
     for i,r in enumerate(poly):draw.polygon([xy(p) for p in r],fill="#435c54" if not i else "#1c3851",
            outline="#7f9d83" if not i else "#638580",width=4)
    style=(("#78968a",3),("#adc6ad",5),("#dad7b2",8),("#f3ca87",12))
    order={"minor":0,"street":1,"main":2,"highway":3}
    for f in sorted(read(repo,"roads")["features"],key=lambda r:order.get(r["properties"].get("kind"),0)):
     geo=f["geometry"];co,width=style[order.get(f["properties"].get("kind"),0)]
     for line in ([geo["coordinates"]] if geo["type"]=="LineString" else geo["coordinates"]):
      if len(line)>1:draw.line([xy(p) for p in line],fill=co,width=width,joint="curve")
    folder=Path('site/assets/maps')
    name='leonida-la-perle-912310a'
    detail=folder/(name+'.webp'); preview=folder/(name+'-anteprima.webp')
    img.save(detail,quality=88,method=6)
    img.resize((510,510),Image.Resampling.LANCZOS).save(preview,quality=86,method=6)
    db={p["id"]:p for p in read(repo,"locations")}
    proof=f"{UPSTREAM}/blob/{REV}/public/data/locations.json"
    def asset(path):return {"path":"assets/maps/"+path.name,"sha256":sha256(path.read_bytes()).hexdigest()}
    def point(id):return {"coords":local(db[id]),"evidence_url":proof}
    assert db['garage-016']['name'].startswith("Del Rio Boulevard")
    spots=[dict(name="Twa Ponya Tattoo",**point('tattoo-008')),dict(name="Aline’s",**point('clothing-068'))]
    a=Path('data/article_map_assets_v1.json'); o=json.loads(a.read_text())
    o['approved']=[z for z in o['approved'] if z['id']!='leonida-la-perle']+[{
     "id":"leonida-la-perle",**asset(detail),"license":"CC-BY-4.0","source_url":f"{UPSTREAM}/tree/{REV}",
     "rights_url":LICENSE,"credit":"Open GTA 6 Map (fbritoferreira e contributori)",
     "exact_places":{"cortile-del-rio":point('garage-016')},"area_shapes":{},"frame":[W*100,H*100],"preview":asset(preview),
     "changes":"Ritaglio e ridisegno di La Perle; i riferimenti provengono da garage-016, tattoo-008 e clothing-068.",
     "landmarks":spots
    }]
    a.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
    b=Path('data/article_maps.json');o=json.loads(b.read_text())
    o['maps']=[m for m in o['maps'] if m['map_id']!='mappa-garage-del-rio']+[{
     "map_id":"mappa-garage-del-rio","article_id":None,"route":"veicoli/pfister-vanessas-growler/",
     "title":"Dove entrare: garage di Del Rio Boulevard","source_url":"https://leonidamotorclub.com/gta-6/map/del-rio-boulevard-garage/",
     "source_label":"Leonida Motor Club: accesso filmato","center":[1050,1050],"zoom":-2,
     "backdrop_id":"leonida-la-perle","places":[{
        "id":"cortile-del-rio","name":"Cortile del garage","region":"La Perle · Del Rio Boulevard","precision":"exact",
        "summary":"Parti da Twa Ponya Tattoo. Attraversa il viale verso est ed entra nel varco prima di Aline’s. Nel cortile riconosci la tenda rossa di Auntie’s Place; guarda a destra per la serranda grigia con il fiocco.",
        "section_id":None,"image_ref":None,"related_guide_url":None,"external_ref_id":None,"coords":local(db["garage-016"])
     }]
    }]
    b.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
    print(detail,detail.stat().st_size,preview.stat().st_size,local(db['garage-016']),spots)

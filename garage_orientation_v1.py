"""Reviewed local orientation maps for the other garage guides.

Coordinates are map data, not game-world measurements or verified doors.
Do not add a location to this registry based on a name match alone.
"""
from html import escape

PROVIDER="https://github.com/fbritoferreira/gta6"
MAPS={
    "port-gellhorn":("garage-010",304.9,397.8,"Port Gellhorn Station","Port Gellhorn · Kelly County",
                    "Cerca la stazione ferroviaria di Port Gellhorn: il garage è subito a nord-ovest della stazione, vicino alla torre dell’acqua."),
    "ne-15th-street":("garage-012",501.5,458.6,"NE 15th Street","Stockyard · Vice City",
                    "A Stockyard cerca il negozio Stock 305: sulla mappa il garage è poco più a sud. Non confonderlo con gli altri parcheggi della zona."),
    "pegassi-residences":("garage-013",512.1,543.3,"Pegassi Residences","Tequesta Retreat · Vice City",
                          "Raggiungi il complesso Pegassi Residences a Tequesta Retreat. Il segnaposto del garage è tra la torre nord e la torre sud."),
    "domestic-timbers":("garage-018",455.265625,498.190625,"Domestic Timbers","Balsero · Vice City",
                        "Cerca il lago di Balsero: il riferimento del garage è a sud-est del lago. Nel gioco segui il punto fissato dalla missione di ritiro della Tempesta."),
}


STOCK_305_PATH = "articoli/stock-305-negozio-ultimate/"
STYLE_PLACES_PATH = "articoli/ultimate-sara-electric-fang/"
STYLE_PLACES = {
    1: ("saras-unisex-salon",
        ("haircut-001",431.9,618.3,"Sara’s Unisex Salon","Hamlet",
         "Nel gioco apri Style → Hair & Beauty e cerca il nome del salone. Usa il pin per orientarti nel quartiere."),
        "Vicino al salone"),
    3: ("electric-fang",
        ("tattoo-001",500.2,454.5,"Electric Fang","Stockyard · Vice City",
         "Sulla mappa il tatuatore è a nord-ovest di Stock 305. Nel gioco usa il filtro Style → Tattoos, non quello per i vestiti."),
        "Vicino al tatuatore"),
}
MAP_DATA = PROVIDER + "/blob/b57d65c20db2596eb33043724b7246745adc1aa3/public/data/locations.json"

STOCK_305 = ("clothing-001", 501.5, 456.8, "Stock 305", "Stockyard · Vice City",
             "Parti dal garage di NE 15th Street: sulla mappa il negozio è subito a nord. Cerca l’insegna STOCK 305.")

def render(base, slug):
    return _render(base, slug, MAPS[slug], "Vicino al garage")

def render_stock_305(base):
    return _render(base, "stock-305", STOCK_305, "Vicino al negozio")

def stock_305_style_link(base):
    return ('<p><strong>Cerchi i tatuaggi, non i vestiti?</strong> '
            '<a href="'+escape(base+STYLE_PLACES_PATH+'#electric-fang-orientation-title',quote=True)+
            '">Vai alla mappa di Electric Fang</a>.</p>')


def render_style_step(base, n):
    if n not in STYLE_PLACES:
        return ""
    slug, entry, label = STYLE_PLACES[n]
    related = ('<p>Se cerchi i vestiti, <a href="'+
               escape(base+STOCK_305_PATH+'#stock-305-orientation-title',quote=True)+
               '">apri la mappa di Stock 305</a>.</p>') if n == 3 else ""
    return _render(base, slug, entry, label, step_panel=True, related=related)


def style_map_source(*, original_tiles=False):
    base = "tessere originali inalterate" if original_tiles else "ritaglio redazionale"
    return ('<li><a href="'+MAP_DATA+'">Open GTA 6 Map · dati dei segnaposti di Hamlet e Stockyard</a>'
            ' · CC BY 4.0, '+base+'. Pin della community, non indirizzi d’ingresso verificati.</li>')


def _render(base, slug, entry, detail_label, *, step_panel=False, related=""):
    heading = "h3" if step_panel else "h2"
    ident,_,_,title,district,hint=entry
    h=lambda s:escape(s,quote=True)
    mid=h(slug+"-orientation")
    url="https://fbritoferreira.github.io/gta6/?id="+ident
    return (
        '<section class="vc-garage-map" data-focused-garage-map="'+h(slug)+'" aria-labelledby="'+mid+'-title">'
        '<'+heading+' id="'+mid+'-title">Dove andare: '+h(title)+'</'+heading+'>'
        '<p><strong>'+h(district)+'</strong>. '+h(hint)+'</p>'
        '<div class="vc-focused-map-view">'
        '<svg id="'+mid+'" viewBox="0 0 640 420" data-detail-view="128 84 384 252" role="img" '
        'aria-labelledby="'+mid+'-img '+mid+'-desc">'
        '<title id="'+mid+'-img">'+h(title+' · '+district)+'</title>'
        '<desc id="'+mid+'-desc">Mappa della zona con un solo segnaposto. '+h(hint)+'</desc>'
        '<image width="640" height="420" href="'+h(base+'assets/garage-orientation/'+slug+'.svg')+'"/>'
        '<g class="vc-map-geography" aria-hidden="true"><path d="M56 100V53M45 67l11-14 11 14" '
        'fill="none" stroke="#fff" stroke-width="4"/><text x="56" y="40" text-anchor="middle">N</text></g>'
        '<g data-map-pin="'+h(ident)+'" transform="translate(320 210)" aria-hidden="true">'
        '<circle r="19" fill="#181925" fill-opacity=".52"/>'
        '<path d="M0 0c-8-12-19-24-19-37a19 19 0 0 1 38 0C19-24 8-12 0 0Z" '
        'fill="#ff75bd" stroke="#181925" stroke-width="3"/><circle cy="-36" r="6.5" fill="#181925"/></g></svg>'
        '</div><p class="vc-map-place"><span aria-hidden="true"></span> '+h(title)+'</p>'
        '<div class="vc-map-controls" role="group" aria-label="Vista della mappa" data-focus-controls hidden>'
        '<button type="button" data-map-view="area" aria-controls="'+mid+'" aria-pressed="true">Vista zona</button>'
        '<button type="button" data-map-view="detail" aria-controls="'+mid+'" aria-pressed="false">'+h(detail_label)+'</button></div>'
        '<p>Il pin della community indica la posizione, non la porta esatta. '
        '<a href="'+h(url)+'" target="_blank" rel="noopener noreferrer">Apri il punto nella mappa originale</a>.</p>'
        '<small>Dati di <a href="'+PROVIDER+'" target="_blank" rel="noopener noreferrer">Open GTA 6 Map</a> '
        '(fbritoferreira), ritagliati e ridisegnati; '
        '<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>.</small>'
        + related + '</section>'
    )

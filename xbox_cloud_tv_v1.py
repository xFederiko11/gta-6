"""Reviewed Samsung TV addition; presentation only, never a new release."""

ARTICLE_ID = "gta-vi-xbox-cloud-remote-play"
PATH = f"articoli/{ARTICLE_ID}/"
WIRE_TV = "https://news.xbox.com/en-us/2026/12/08/grand-theft-auto-6-xbox-cloud-samsung-tvs-gta/"
WIRE_REMOTE = "https://news.xbox.com/en-us/2026/11/23/grand-theft-auto-vi-xbox-cloud-and-remote-play/"


def enrich(row):
    if row["id"] != ARTICLE_ID:
        return row

    procedure = row["procedure"]
    return {
        **row,
        "answer": (
            "Puoi giocare a GTA VI senza console né download del gioco su alcuni TV Samsung dal 2021 in poi: "
            "usa l’app Xbox con un controller Bluetooth compatibile. Su Xbox One puoi usare il cloud se disponibile. "
            "Remote Play è diverso: GTA VI gira sulla tua Xbox Series X|S, non sui server Xbox."
        ),
        "procedure": {
            **procedure,
            "where": (
                "App Xbox su un TV Samsung compatibile, cloud su Xbox One e altri dispositivi supportati, "
                "oppure Remote Play dalla tua Series X|S con GTA VI installato."
            ),
            "warnings": (
                "L’accesso e le modalità cloud dipendono da mercato, dispositivo e account. GTA VI si acquista a parte. "
                "Non abbiamo provato lo streaming sui singoli modelli di TV."
            ),
            "steps": [
                *procedure["steps"],
                {
                    "action": "Sul TV Samsung compatibile apri l’app Xbox, accedi al tuo account e abbina un controller Bluetooth compatibile.",
                    "check": "Cerca GTA VI. Se lo possiedi già su Xbox, usa l’account con cui l’hai acquistato. Altrimenti puoi comprarlo nell’app o nello Store Xbox.",
                },
                {
                    "action": "Nella scheda di GTA VI scegli una modalità di streaming tra quelle visibili nell’app e avvia il gioco.",
                    "check": "Non servono una console o il download del gioco. Se l’app o l’avvio in cloud non compaiono, controlla il modello del TV, il Paese e l’idoneità dell’account prima di pagare.",
                },
            ],
        },
        "sections": [
            {
                "title": "Samsung: compatibilità e connessione",
                "text": (
                    "Xbox indica alcuni Smart TV Samsung usciti dal 2021 in poi, non tutti. Cerca l’app Xbox sul TV o verifica il modello "
                    "nel Samsung Gaming Hub. Per una sessione stabile Xbox consiglia almeno 20 Mbps, preferibilmente via cavo Ethernet o Wi‑Fi a 5 GHz."
                ),
            },
            {
                "title": "Il gioco e le ore di streaming sono due cose diverse",
                "text": (
                    "Se possiedi già GTA VI su Xbox non devi ricomprarlo. Xbox annuncia tre modi di fare streaming: tempo cloud compreso "
                    "nel piano Game Pass, ore acquistabili a parte senza abbonamento oppure streaming con pubblicità senza sovrapprezzo. "
                    "Le opzioni effettive variano per Paese, dispositivo e account. La modalità con pubblicità, quando disponibile, non rende gratuito il gioco."
                ),
            },
            *row["sections"],
        ],
    }

"""Offline regression: exact original diagrams, old photo gate, no network."""
from html import escape
import hashlib
import unittest
import infographic_cards_v1 as inf
import public_cover_contract_v1 as c


def page(path,kind,digest,card=None):
    cover=c.cover_for(path)
    meta={"gta6:cover-kind":kind,"gta6:cover-sha256":digest}
    alt="Foto di prova"
    caption="Foto di prova"
    if card:
        meta.update({"gta6:infographic-id":card["id"],"gta6:infographic-revision":inf.revision(card)})
        alt=inf.LABEL+": "+card["headline"]+". Non screenshot di gameplay."
        caption=inf.LABEL+" · fonti nella guida"
    return ('<link rel="canonical" href="'+c.BASE+path+'">'
            +''.join('<meta name="'+key+'" content="'+value+'">' for key,value in meta.items())
            +'<meta property="og:image" content="'+cover+'"><meta name="twitter:image" content="'+cover+'">'
            +'<meta property="og:image:alt" content="'+escape(alt,quote=True)+'">'
            +'<meta name="twitter:image:alt" content="'+escape(alt,quote=True)+'">'
            +'<h1>Guida</h1><figure data-article-cover="shared-social"><img src="'+cover+
             '" width="1200" height="630" alt="'+escape(alt,quote=True)+'"><figcaption>'+caption+'</figcaption></figure>')


class PublicCoverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviewed=c.reviewed_cards()

    def test_both_pilot_cards_independently_reproduced(self):
        self.assertEqual(set(self.reviewed),set(c.PILOT))
        for path,(card,digest) in self.reviewed.items():
            raw=inf.jpeg(card)
            html=page(path,"original_illustration",digest,card)
            self.assertEqual(c.verify(path,html,raw,"image/jpeg",self.reviewed),
                             ("PUBLIC_ORIGINAL_INFOGRAPHIC_SHA256_OK",digest))
            variants=[html.replace(card["id"],"unreviewed"),
                      html.replace(inf.revision(card),"0"*64),
                      html.replace("Non screenshot di gameplay.","Screenshot"),
                      html.replace('width="1200"','width="800"'),
                      html.replace("</h1>","</h1><p>Non immediata</p>"),
                      html.replace(c.BASE+path,c.BASE+"salvare-auto/",1),
                      html+html,
                      page(path,"original_illustration",digest)]
            for bad in variants:
                with self.subTest(path=path,bad=bad[:100]):
                    with self.assertRaises((AssertionError,IndexError)):
                        c.verify(path,bad,raw,"image/jpeg",self.reviewed)
            other=inf.jpeg(next(v[0] for k,v in self.reviewed.items() if k!=path))
            bad=page(path,"original_illustration",hashlib.sha256(other).hexdigest(),card)
            with self.assertRaises(AssertionError):
                c.verify(path,bad,other,"image/jpeg",self.reviewed)
            with self.assertRaises(AssertionError):
                c.verify(path,html,raw,"text/html",self.reviewed)

    def test_no_generic_original_cover_on_photo_routes(self):
        card,digest=next(iter(self.reviewed.values()))
        raw=inf.jpeg(card)
        for path in set(c.PHOTO_PATHS)-set(c.PILOT):
            for kind in ("official_game_photo","approved_gameplay"):
                html=page(path,kind,digest)
                self.assertEqual(c.verify(path,html,raw,"image/jpeg",self.reviewed),
                                 ("PUBLIC_GAME_PHOTO_SHA256_OK",digest))
                with self.assertRaises(AssertionError):
                    c.verify(path,html.replace(digest,"0"*64),raw,"image/jpeg",self.reviewed)
            with self.assertRaises(AssertionError):
                c.verify(path,page(path,"original_illustration",digest,card),raw,"image/jpeg",self.reviewed)

    def test_approved_gameplay_precedes_pilot_but_is_not_diagram_evidence(self):
        for path,(card,digest) in self.reviewed.items():
            raw=inf.jpeg(card)
            self.assertEqual(c.verify(path,page(path,"approved_gameplay",digest),raw,"image/jpeg",self.reviewed),
                             ("PUBLIC_GAME_PHOTO_SHA256_OK",digest))
            with self.assertRaises(AssertionError):
                c.verify(path,page(path,"approved_gameplay",digest,card),raw,"image/jpeg",self.reviewed)
            with self.assertRaises(AssertionError):
                c.verify(path,page(path,"official_game_photo",digest),raw,"image/jpeg",self.reviewed)


if __name__=="__main__":unittest.main()

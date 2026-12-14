import unittest

import garage_atlas_v1 as atlas


class GaragePickupFAQTest(unittest.TestCase):
    def test_existing_atlas_has_scoped_pickup_faq_and_source_anchor(self):
        html = atlas.render("/gta-6/", set())
        faq = html.split('<section id="garage-ritiro-refurtiva">', 1)[1].split('</section>', 1)[0]
        self.assertIn('<strong>Nico</strong> per Yasmani', faq)
        self.assertIn('<strong>Dook</strong> per Tyrone', faq)
        self.assertIn('consegna di persona, non un ritiro', faq)
        self.assertIn('Non è un requisito confermato per tutti', faq)
        self.assertIn('Non abbiamo verificato quali garage siano compatibili', faq)
        self.assertIn('href="#fonti-ritiro-refurtiva"', faq)
        self.assertEqual(html.count('id="fonti-ritiro-refurtiva"'), 1)
        sources = html.split('id="fonti-ritiro-refurtiva"', 1)[1].split('</li>', 1)[0]
        for marker in ('gta-6-where-to-sell-stolen-goods',
                       'gta-6-yasmanis-jewelry-jobs-walkthrough#after-the-mission',
                       'allthings.how/gta-6-robberies-list/'):
            self.assertIn(marker, sources)

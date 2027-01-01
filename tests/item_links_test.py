"""python3 tests/item_links_test.py (wizard-os#2017): every saved place an agent gets links to that place in Maps."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
os.environ['DATA_DIR'] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'app'))
import server  # noqa: E402


class ItemLinks(unittest.TestCase):
    def test_saved_and_listed_places_link_to_themselves(self):
        made = server.call_tool('save_place', {'name': 'Blue Cafe', 'lat': 13.74, 'lon': 100.53})['place']
        self.assertEqual(made['link'], '/wizard-os-home/?open=maps&page=%23place%3D' + made['id'])
        server.call_tool('save_place', {'name': 'Pier', 'lat': 13.7, 'lon': 100.5, 'id': 'pier-1'})
        places = server.call_tool('list_places', {})['places']
        self.assertEqual({p['name']: p['link'].rsplit('%3D', 1)[1] for p in places}, {'Blue Cafe': made['id'], 'Pier': 'pier-1'})
        self.assertNotIn('link', server.maps.list_places()['places'][0], "the page's own API is unchanged")
        server.maps._photon = lambda *_: {'features': []}
        found = server.call_tool('search_places', {'q': 'Pier'})['saved']
        self.assertEqual([p['link'] for p in found], [next(p['link'] for p in places if p['id'] == 'pier-1')], 'a saved place found by search too')
        self.assertEqual(server.call_tool('delete_place', {'id': 'pier-1'}), {'deleted': 'pier-1'})


if __name__ == '__main__':
    unittest.main()

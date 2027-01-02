#!/usr/bin/env python3
"""Maps installs the first time, also on a box with few processors; limits on a bigger box stay what they were."""
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import package  # noqa: E402

COMPOSE = ROOT / 'runtipi/docker-compose.yml'


class ProcessorLimits(unittest.TestCase):
    def test_limits_work_on_any_number_of_processors(self):
        services = yaml.safe_load(COMPOSE.read_text())['services']
        for name, svc in services.items():
            self.assertNotIn('cpus', svc, f'{name}: Docker refuses `cpus` above what the box has')
        self.assertEqual({n: s['cpu_quota'] / s['cpu_period'] for n, s in services.items() if n != 'maps-data'},
                         {'maps': 2, 'maps-search': 3, 'maps-routing': 4, 'maps-transit': 2})

    def test_the_app_waits_for_a_data_folder_it_can_write(self):
        services = yaml.safe_load(COMPOSE.read_text())['services']
        self.assertEqual(services['maps']['depends_on'], {'maps-data': {'condition': 'service_completed_successfully'}})
        init = services['maps-data']
        self.assertEqual((init['user'], init['cap_add'], init['restart']), ('0:0', ['CHOWN'], 'no'))
        self.assertIn('chown 1000:1000 /data', init['command'][-1])

    def test_recipe_is_the_generated_one(self):
        before = COMPOSE.read_text()
        try:
            package.main()
            self.assertEqual(COMPOSE.read_text(), before)
        finally:
            COMPOSE.write_text(before)


if __name__ == '__main__':
    unittest.main()

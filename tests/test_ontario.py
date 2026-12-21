import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import guides, ontario
from build import ROOT
import shutil


class OntarioTests(unittest.TestCase):
    def test_geometry_and_transfer_checks(self):
        with self.assertRaises(ValueError):
            ontario.point(dict(geometry=dict(type='Point', coordinates=[45,-75])), 'ottawa')
        with patch.object(ontario.toronto, 'read', side_effect=[{},dict(count=10),dict(features=[])]):
            with self.assertRaises(ValueError):
                ontario.layer('example',1)

    def test_escape_and_filters(self):
        tags,html=guides.entry(dict(kind='Fountain',name='<park>',xy=[-75,45],outdoor=True))
        self.assertIn('outdoor',tags)
        self.assertIn('&lt;park&gt;',html)
        self.assertNotIn('<park>',html)

    def test_inventory_and_probes(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp)/'site'
            shutil.copytree(ROOT/'web',stage)
            guides.publish(stage)
            urls=ET.parse(stage/'sitemap.xml').findall('.//{*}loc')
            self.assertEqual(len(urls),7)
            self.assertIn(guides.BASE+'coquihalla/',[u.text for u in urls])
            for city in guides.NOTES:
                html=(stage/'cities'/city/'index.html').read_text()
                self.assertIn('Licence',html)
                self.assertIn('?city='+city,html)
                self.assertIn('data-tags=',html)
            for key in ('hamilton','ottawa','toronto-washrooms'):
                status=json.loads((stage/(key+'-status.json')).read_text())
                data=json.loads((stage/(key+'.json')).read_text())
                self.assertEqual(status['retrieved'],data['retrieved'])
                self.assertEqual(status['fountains']+status['washrooms'],len(data['facilities']))

import unittest
from scripts.coquihalla import area


class DirectionReview(unittest.TestCase):
    def setUp(self):
        self.site = dict(REST_AREA_NUMBER='R0181', REST_AREA_NAME='COQUIHALLA LAKES NB',
            ASSOCIATED_NUMBERED_ROUTE='5', DIRECTION_OF_TRAFFIC='Northbound',
            ACCESS_RESTRICTION='Southbound', DIRECT_ACCESS_IND='Yes', NUMBER_OF_TOILETS=5,
            TOILET_TYPE='Flush', NUMBER_OF_TABLES=0, WHEELCHAIR_ACCESS_TOILET_IND='Yes',
            ACCOM_COMMERCIAL_TRUCKS_IND='No', OPEN_YEAR_ROUND_IND='Yes')

    def test_no_median_crossing(self):
        with self.assertRaises(ValueError):
            area([self.site],'R0181','SB')
        self.site['ACCESS_RESTRICTION']='No Restriction'
        with self.assertRaises(ValueError):
            area([self.site],'R0181','SB')

    def test_no_parallel_route_and_no_stale_duplicate(self):
        duplicate = dict(self.site,ASSOCIATED_NUMBERED_ROUTE='5A',TOILET_TYPE='Pit')
        self.assertEqual(area([duplicate,self.site],'R0181','NB')['kind'],'Flush')
        with self.assertRaises(ValueError):
            area([duplicate],'R0181','NB')
        with self.assertRaises(ValueError):
            area([self.site,self.site],'R0181','NB')

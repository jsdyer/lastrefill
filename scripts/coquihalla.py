"""Recheck BC rest area attributes against the reviewed July 2026 LKI exits."""
from datetime import date
import argparse
import json
from pathlib import Path

# All distances are integer hundredths of a kilometre, from the start of each
# directional LKI segment. These are mainline *exit* stations, never entrances.
# Each record contains a BC area number, the local station and the LKI PDF page.
DIRECTIONS = {
    'NB': [
        (2190,10937,'Othello · Hope',[
            ('R0179',3280,227),('R0181',4794,228),('R0096',5049,228)]),
        (2192,398,'Coldwater · Merritt',[]),
        (2094,7226,'Nicola · Merritt',[
            ('R0091',524,238),('R0212',5690,240)]),
        (None,0,'Afton · Kamloops',[])
    ],
    'SB': [
        (2095,7212,'Afton · Kamloops',[('R0200',5157,242)]),
        (2193,398,'Nicola · Merritt',[]),
        (2191,10989,'Coldwater · Merritt',[
            ('R0096',5766,233),('R0180',6081,234),('R0097',6999,234)]),
        (None,0,'Othello · Hope',[])
    ]
}
# Match route AND site number AND name. BC reuses IDs such as R0091 on other highways.
NAMES = {'R0179':'BOX CANYON', 'R0181':'COQUIHALLA LAKES NB',
         'R0096':'BRITTON CREEK', 'R0091':'CLAPPERTON CHAIN UP',
         'R0212':'INKS LAKE BRAKE CHECK', 'R0200':'CLAPPERTON BRAKE CHECK',
         'R0180':'COQUIHALLA LAKES SB', 'R0097':'ZOPKIOS'}
SPECIAL = {'R0179':'Chain-up area', 'R0091':'Chain-up area',
           'R0212':'Brake check', 'R0200':'Brake check', 'R0097':'Brake check · Exit 217'}
LKI = ('https://www2.gov.bc.ca/assets/gov/driving-and-transportation/transportation-infrastructure/'
       'engineering-standards-and-guidelines/traffic-engineering-and-safety/highway-safety/lki/lki_bc_202607.pdf')


def area(records, code, direction):
    row, = (item for item in records if item['ASSOCIATED_NUMBERED_ROUTE']=='5'
            and item['REST_AREA_NUMBER']==code and item['REST_AREA_NAME']==NAMES[code])
    direct = code!='R0096'
    # Britton Creek is the single manually verified shared interchange. A lack
    # of restrictions does not generally allow using the opposite carriageway.
    allowed, banned = ('Northbound','Southbound') if direction=='NB' else ('Southbound','Northbound')
    if not direct:
        allowed, banned = 'Northbound','No Restriction'
    if (row['DIRECTION_OF_TRAFFIC']!=allowed or row['ACCESS_RESTRICTION']!=banned or
            row['DIRECT_ACCESS_IND']!=('Yes' if direct else 'No')):
        raise ValueError('Review direction and access at '+code)
    def flag(field):
        return {'Yes':True,'No':False,None:None}[row[field]]
    if not row['NUMBER_OF_TOILETS'] or row['NUMBER_OF_TOILETS']<1:
        raise ValueError('Review toilets at '+code)
    return dict(code=code,name=NAMES[code].replace(' NB','').replace(' SB','').replace(
        ' BRAKE CHECK','').replace(' CHAIN UP','').title(),special=SPECIAL.get(code),
        toilets=row['NUMBER_OF_TOILETS'],kind=row['TOILET_TYPE'],tables=row['NUMBER_OF_TABLES'],
        wheelchair=flag('WHEELCHAIR_ACCESS_TOILET_IND'),trucks=flag('ACCOM_COMMERCIAL_TRUCKS_IND'),
        year=flag('OPEN_YEAR_ROUND_IND'),direct=direct)


def inventory(features, retrieved):
    records = [item['properties'] for item in features]
    output = dict(retrieved=date.fromisoformat(retrieved).isoformat(),lki=LKI)
    for direction, legs in DIRECTIONS.items():
        start, landmarks, stops = 0, [], []
        for segment,length,origin,exits in legs:
            landmarks.append(dict(at=start,name=origin))
            for code,local,page in exits:
                if local<0 or local>=length or (stops and stops[-1]['at']>=start+local):
                    raise ValueError('Review exit station')
                stops.append(dict(at=start+local,segment=segment,local=local,page=page,
                                  **area(records,code,direction)))
            start += length
        output[direction] = dict(length=start,landmarks=landmarks,stops=stops)
    return output


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('geojson',type=Path)
    cli.add_argument('--retrieved',required=True)
    args=cli.parse_args()
    result=inventory(json.loads(args.geojson.read_text())['features'],args.retrieved)
    output=Path(__file__).resolve().parents[1]/'web/coquihalla/stops.json'
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n', encoding='utf-8')

"""Exercise the built application at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import json
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.locator('#summary strong').wait_for()
                assert 'Second Beach' in page.locator('#stops').inner_text()
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/?radius=100&filter=year&from=800#stops")
                page.get_by_text("Stanley Park - Second Beach is 1,066 m ahead", exact=False).wait_for()
                assert page.locator('#radius').input_value() == '100'
                assert page.locator('#stops a[href*="mapid"]').count() >= 1
                assert 'from=800' in page.locator('#example-link').get_attribute('href')
                page.locator('#radius').select_option('250')
                page.locator('#filter').select_option('all')
                page.get_by_text('Second Beach pool deck', exact=True).wait_for()
                snapshot = json.loads((ROOT/'web/data.json').read_text())
                washrooms = [f for f in snapshot['facilities'] if f['kind']=='Washroom']
                bathhouse = next(f for f in washrooms if f['name']=='English Bay Beach Park' and f['location']=='Bathhouse')
                detail = page.locator('#stops article').filter(has_text='English Bay Beach Park').filter(has_text='Bathhouse').filter(has_text='Washroom')
                expected = ' · '.join(label + ': ' + (bathhouse[key] or 'unknown')
                                      for key, label in [('winter','Winter'),('summer','Summer'),('accessible','Wheelchair access')])
                assert expected in detail.inner_text()
                winter = sum(bool((f['winter'] or '').strip()) for f in washrooms)
                assert f'winter hours for {winter},' in page.locator('#city-note').inner_text()
                page.locator('#wash').uncheck()
                assert 'Wheelchair access:' not in page.locator('#stops').inner_text()
                sent = []
                page.on('request', lambda req: sent.append((req.method,req.url)))
                page.locator('#file').set_input_files(dict(name='outside.gpx', mimeType='application/gpx+xml',
                    buffer=b'<gpx><trk><trkseg><trkpt lat="49.4" lon="-122.9"/><trkpt lat="49.41" lon="-122.9"/></trkseg></trk></gpx>'))
                page.get_by_text('Outside coverage', exact=True).first.wait_for()
                page.get_by_text('This track does not enter the City of Vancouver.').wait_for()
                assert all(m=='GET' and '/example-tool/' in url for m,url in sent),sent
                page.locator('#file').set_input_files(dict(name='bad.gpx', mimeType='application/gpx+xml', buffer=b'not xml'))
                page.get_by_text('Choose a valid GPX track or route.', exact=True).wait_for()
                page.locator('#example').click()
                page.get_by_text('English Bay to Second Beach',exact=True).wait_for()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                page.locator('#city').select_option('toronto')
                page.get_by_text('The Esplanade · straight-line example', exact=True).wait_for()
                page.locator('#filter').select_option('all')
                page.locator('#stops a[href*="toronto.ca"]').first.wait_for()
                assert 'city=toronto' in page.locator('#example-link').get_attribute('href')
                assert page.locator('#wash').is_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.locator('#filter').select_option('year')
                page.get_by_text('No matching facilities.',exact=False).wait_for()
                page.locator('#file').set_input_files(dict(name='toronto.gpx',mimeType='application/gpx+xml',
                    buffer=b'<gpx><rte><rtept lat="43.6468" lon="-79.37637"/><rtept lat="43.6497" lon="-79.3619"/></rte></gpx>'))
                page.get_by_text('Entire track within Toronto coverage.',exact=False).wait_for()
                page.locator('#city').select_option('vancouver')
                page.get_by_text('This track does not enter the City of Vancouver.').wait_for()
                assert page.locator('#routeName').inner_text()=='toronto.gpx'
                base = f"http://127.0.0.1:{server.server_port}/example-tool/"
                page.set_viewport_size({"width": 320, "height": 760})
                for city,feature in [('hamilton','bottle'), ('ottawa','outdoor')]:
                    page.goto(base+'?city='+city)
                    page.locator('#summary strong').wait_for()
                    assert page.locator('#city').input_value()==city
                    page.locator('#filter').select_option(feature)
                    page.locator('#gap-list summary').click()
                    page.locator('#gaps li').first.wait_for()
                    assert page.locator('#stops a[href*="openstreetmap"]').count()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.locator('#browse').click()
                    page.locator('#type').select_option(feature)
                    assert page.locator('article:visible').count()==15
                    page.locator('#more').click()
                    assert page.locator('article:visible').count()>15
                    page.locator('#query').fill('unlikely-match-999')
                    assert 'No matches' in page.locator('#count').inner_text()
                    page.locator('#query').fill('Park')
                    assert page.locator('article:visible').count()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert not errors, errors
                browser.close()
            print("Browser checks passed")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()

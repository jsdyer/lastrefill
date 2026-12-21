# Last Refill

[Open Last Refill](https://coolcode.ca/lastrefill/) to measure the longest stretch of a Vancouver, Toronto, Hamilton or Ottawa route without a mapped municipal drinking fountain. The included 2 km example follows City bikeway centreline segments from English Bay to Second Beach. You can also open a local GPX.

<!-- coolcode:guide -->
On the Coquihalla, compare northbound and southbound washroom exits between Hope and Kamloops. Try flush toilets and toggle direct access to see where Exit 228 matters. Print the sheet before leaving.
Try Hamilton’s Bayfront Park example at 200 metres. Open the ranked refill gaps, then switch to reported bottle fillers and see which stretch grows. In Ottawa compare year-round stops with outdoor fountains. Many indoor stops depend on building hours. Toronto pairs seasonal park water postings with washrooms, and Vancouver’s English Bay example shows how winter schedules change the options. Browse each city by street or park without a file, or open a private GPX to measure covered sections. Washrooms never shorten a refill gap.
<!-- /coolcode:guide -->

A [saved example reading](https://coolcode.ca/lastrefill/?radius=100&filter=year&from=800#stops) opens the English Bay track at 800 metres with a 100-metre search radius and posted year-round fountains. The reading shows the subtraction behind the remaining distance. Each Vancouver fountain links to its City of Vancouver MAPID. The link beside the reading carries the current example settings.

## Coquihalla washrooms

[Open the Highway 5 strip](https://coolcode.ca/lastrefill/coquihalla/). Distances start at Othello in Hope or Afton in Kamloops. Enter kilometres along the strip or select a landmark. A stop at the selected position still counts. Mark it passed to move the start 10 metres past its exit. The second figure gives the extra distance beyond the next matching exit. For example, with flush toilets selected northbound, the first match is Coquihalla Lakes (47.94 km), followed by Britton Creek (50.49 km). The extra distance is 2.55 km. Requiring direct access removes Britton Creek.

The route covers 185.61 km northbound and 185.99 km southbound. Eight BC rest areas appear at nine reviewed exit stations. Only Britton Creek has a shared interchange verified for both directions. The road log shows an additional northbound Zopkios exit but the facility inventory restricts access from that direction. We omit that approach. Special-use sites are labelled and can be excluded. Toilet, accessibility, parking and seasonal records describe the inventory, with no live confirmation of access or opening hours. Towns and private stops are outside this review. Nothing here changes the municipal GPX calculations.

- [BC Ministry of Transportation rest areas](https://catalogue.data.gov.bc.ca/dataset/af9f5551-e605-4a6d-a056-444b680ed4ed), [ArcGIS layer 3](https://delivery.maps.gov.bc.ca/arcgis/rest/services/whse/bcgw_pub_whse_imagery_and_base_maps/MapServer/3). Retrieved 21 December 2026. Contains information licensed under the [Open Government Licence – British Columbia](https://www2.gov.bc.ca/gov/content/data/open-data/open-government-licence-bc).
- [BC Landmark Kilometre Inventory, July 2026 (PDF)](https://www2.gov.bc.ca/assets/gov/driving-and-transportation/transportation-infrastructure/engineering-standards-and-guidelines/traffic-engineering-and-safety/highway-safety/lki/lki_bc_202607.pdf), pages 225–243. Published distances along each carriageway run to the exit junction. Ramp lengths are omitted. Segments 2190, 2192 and 2094 run north, and 2095, 2193 and 2191 run south. Directional stationing avoids snapping a point across a median or onto a nearby parallel route.
- To refresh this separate snapshot, manually check mainline distances, site numbers, signs and interchanges against the latest log. Query layer 3 with `where=1=1`, `outFields=*`, `outSR=4326` and `f=geojson`. Run `python3 scripts/coquihalla.py rest-areas.geojson --retrieved YYYY-MM-DD` with the actual retrieval date. The importer checks the associated highway, site number, name, direction, restrictions and direct-access flag. Review the diff before publishing. New facilities require review and explicit inclusion.

Trip links carry direction, kilometres and filters in the URL fragment. No GPS readings, GPX data or persistent storage are used by the highway strip. The print sheet retains the reference dates and access caveats.

## Reading your route

The Vancouver default counts fountains with explicit year-round operation. All mapped seasons also includes unknown seasons, so a stop in that view may be closed. City fountain data last changed in June 2022. The app shows each dataset's source date independently of its retrieval date. Washrooms do not count as refill stops. The planner and city directory show how many Vancouver washrooms have winter hours, summer hours or wheelchair access information. An unknown value means the export omitted that detail. Check the [park washroom listings](https://covapp.vancouver.ca/parkfinder/FindFacilityType.aspx?InFT=53) and [Stanley Park notices](https://vancouver.ca/parks-recreation-culture/stanley-park.aspx) before relying on the English Bay bathhouse or another stop.

The offline build reconciles Vancouver facilities against the published counts and writes `washroom_coverage` in `status.json`. If fewer than half the washrooms supply any one of those three fields, the build warns and publishes the reported values. Missing fields, invalid types, a completely empty column or inconsistent totals fail the build. Compare the City export with the last complete inventory before interpreting a drop. The planner never fills blanks with older hours.

GPX tracks and routes are processed in browser memory. CoolCode counts page opens by tool ID. The count excludes files and route locations. The app measures the geodesic length of each recorded segment and projects city points onto it in local metre coordinates. Search radii range from 50 to 500 metres. Offset measures straight-line proximity. A nearby point may require a longer detour or be inaccessible behind a gate or across a road. Use the ordered list for the full information shown on the route strip.

Repeated passes can count when the track leaves and re-enters the search radius. Distances accumulate over recorded GPX segments, excluding the breaks between them. The City boundary partitions each segment at jurisdiction crossings. Gaps include the distance from the start of a covered stretch to its first refill, between refills, and from the last refill to the end. A covered stretch with no matching points counts in full. Outside portions do not contribute. GPX track points take precedence over route points. The size limit is 12 MB and 50,000 points.

## Toronto coverage

[Try Toronto](https://coolcode.ca/lastrefill/?city=toronto). The straight line near The Esplanade demonstrates the distance calculation. It supplies no walking directions. Switching cities keeps an imported GPX on the device and measures it again against the selected municipal outline. Only one city is active at a time.

Toronto reports seasonal park water, normally turned on in May and off in October. The default uses only records the City marked open (status 1). Each stop shows the posting date, which can be much older than the export. A summer flag is no assurance of winter service. The inventory option includes closures (0) and alerts (2) for planning. No Toronto record qualifies for the year-round filter. Dog-only fountains and generic taps are excluded. Combined units qualify if they include a drinking fountain or bottle filler. The separate [washroom inventory](https://open.toronto.ca/dataset/washroom-facilities/) includes posted hours, alerts and accessibility details where supplied. The fountain filter leaves washroom listings unchanged.

Contains information licensed under the [Open Government Licence – Toronto](https://open.toronto.ca/open-data-licence/). [Parks Drinking Fountains](https://open.toronto.ca/dataset/parks-drinking-fountains/) supplies points and posted statuses. Shared edges of the 25 [City Wards](https://open.toronto.ca/dataset/city-wards/) cancel to form the outline. Internal seam slivers under one square metre are ignored. The collector stops for review if larger separate rings appear.

Toronto can assign the same `ASSET_ID` to two drinking water stations at different points. Both stay on the map. A refresh stops for review if an asset number is missing, two fountains share both a number and mapped point, or two washrooms share a number. These checks apply within each inventory. The export's `_id` can change when rows are reordered.

Run `python3 scripts/toronto.py` to refresh the Toronto water layer alone during development. The scheduled refresh validates all four cities before publication. If a required download fails the last successful deployment stays online. [Toronto status](https://coolcode.ca/lastrefill/toronto-status.json) has its own retrieval date, source dates and count. The existing status file remains Vancouver-only.

## Hamilton and Ottawa

[Hamilton](https://coolcode.ca/lastrefill/?city=hamilton) includes [drinking fountains](https://www.arcgis.com/home/item.html?id=a7b5655b5d6145de936a20a841e99cb1) and [park washrooms](https://www.arcgis.com/home/item.html?id=a587bf2faa4b4e91bf193022ca118f3e). The bottle filter requires an explicit Yes. Operating seasons are unknown in this layer. Contains public sector Data made available under the [City of Hamilton’s Open Data Licence](https://www.hamilton.ca/city-initiatives/strategies-actions/open-data-licence-terms-and-conditions).

[Ottawa](https://coolcode.ca/lastrefill/?city=ottawa) uses the [public drinking fountain inventory](https://www.arcgis.com/home/item.html?id=44ae281b5c6e4b5ab883b82d43bf00e9) and a dissolved 24-ward outline. This inventory omits washrooms. The source date is the latest edit among individual records, November 24, 2023 in the initial snapshot. Building hours and closures may have changed. Contains information licensed under the [Open Government Licence – City of Ottawa](https://ottawa.ca/en/mobile-apps-and-open-data/open-data-licence-version-20).

Both examples are straight lines for testing proximity. The gap list ranks up to 20 positive covered intervals. [City inventories](https://coolcode.ca/lastrefill/cities/) count municipal records, which can share premises. Opening a map link sends only the chosen public facility coordinates to OpenStreetMap. The GPX stays local.

Run `python3 scripts/ontario.py` for these cities and Toronto washrooms. The build generates `hamilton-status.json`, `ottawa-status.json` and `toronto-washrooms-status.json` with retrieval dates, source dates and layer counts. The city pages and their sitemap rebuild from the same snapshots.

## Sources and refresh

Contains information licensed under the [Open Government Licence – Vancouver](https://opendata.vancouver.ca/pages/licence/). City of Vancouver sources: [drinking fountains](https://opendata.vancouver.ca/explore/dataset/drinking-fountains/), [public washrooms](https://opendata.vancouver.ca/explore/dataset/public-washrooms/), [city boundary](https://opendata.vancouver.ca/explore/dataset/city-boundary/) and [bikeways](https://opendata.vancouver.ca/explore/dataset/bikeways/). The sample comes from 16 connected, identified bikeway segments. It is a route illustration independent of temporary street and park closures.

The daily refresh downloads complete exports and validates their catalogue counts, boundary continuity and sample route connections before publishing. The site builds offline from the committed snapshot. Run `python3 scripts/refresh.py` to refresh, `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests`, and `python3 scripts/build.py`. The browser smoke check is `python3 tests/browser_smoke.py` with Chromium and the test dependencies installed.

<!-- schedule-reliability -->
## Schedule reliability

Public GitHub repositories can have scheduled workflows disabled after 60 days of inactivity. A separate weekly [schedule guard](.github/workflows/schedule-guard.yml) calls GitHub's enable-workflow API for an explicit list of refresh workflows and itself. It can restore workflows disabled for inactivity, preserves manually disabled workflows, and runs independently of collection failures.

The separate schedule guard remains a mitigation, not a scheduling guarantee. The independent [CoolCode refresh watchdog](https://github.com/jsdyer/jsdyer.github.io/blob/main/services/refresh-watchdog/README.md) is maintained in GitHub and uses the generated workflow and freshness registry; do not maintain another target list here. Using it requires installation on a Linux server and GitHub credentials with access to this repository. A generated target does not prove that a private server has adopted it; verify the installed service's report. The guard does not collect data, create dummy commits or change source/check timestamps. Successful collection and published data freshness still need monitoring.
<!-- /schedule-reliability -->

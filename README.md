# Last Refill

[Open Last Refill](https://coolcode.ca/lastrefill/) to measure the longest stretch of a Vancouver or Toronto route without a mapped municipal drinking fountain. The included 2 km example follows City bikeway centreline segments from English Bay to Second Beach. You can also open a local GPX.

<!-- coolcode:guide -->
Choose the city before opening a GPX. Toronto has seasonal park fountains and bottle fillers. Compare the dated open flags with the full inventory along the illustrative Esplanade line. A summer status can persist into winter. On the Vancouver English Bay ride, compare posted year-round fountains with all mapped seasons. The Second Beach pool-deck fountain appears in the second view. Open a GPX to see distances along your own track, washroom hours and the kilometres where Vancouver’s municipal coverage ends.
<!-- /coolcode:guide -->

A [saved example reading](https://coolcode.ca/lastrefill/?radius=100&filter=year&from=800#stops) opens the English Bay track at 800 metres with a 100-metre search radius and posted year-round fountains. The reading shows the subtraction behind the remaining distance. Each Vancouver fountain links to its City of Vancouver MAPID. The link beside the reading carries the current example settings.

## Reading your route

The Vancouver default counts fountains with explicit year-round operation. All mapped seasons also includes unknown seasons, so a stop in that view may be closed. City fountain data last changed in June 2022. The app shows each dataset's source date independently of its retrieval date. Washrooms show both summer and winter posted hours and reported wheelchair access. They do not count as refill stops. At English Bay Beach Park the usual winter bathhouse opening time is 10 a.m. The exports have no live closure status. [Stanley Park notices](https://vancouver.ca/parks-recreation-culture/stanley-park.aspx) and [park washroom listings](https://covapp.vancouver.ca/parkfinder/FindFacilityType.aspx?InFT=53) provide separate operating information.

GPX tracks and routes are processed in browser memory. CoolCode counts page opens by tool ID. The count excludes files and route locations. The app measures the geodesic length of each recorded segment and projects city points onto it in local metre coordinates. Search radii range from 50 to 500 metres. Offset measures straight-line proximity. A nearby point may require a longer detour or be inaccessible behind a gate or across a road. Use the table for the full information shown on the route strip.

Repeated passes can count when the track leaves and re-enters the search radius. Distances accumulate over recorded GPX segments, excluding the breaks between them. The City boundary partitions each segment at jurisdiction crossings. Gaps include the distance from the start of a covered stretch to its first refill, between refills, and from the last refill to the end. A covered stretch with no matching points counts in full. Outside portions do not contribute. GPX track points take precedence over route points. The size limit is 12 MB and 50,000 points.

## Toronto coverage

[Try Toronto](https://coolcode.ca/lastrefill/?city=toronto). The straight line near The Esplanade demonstrates the distance calculation. It supplies no walking directions. Switching cities keeps an imported GPX on the device and measures it again against the selected municipal outline. Only one city is active at a time.

Toronto reports seasonal park water, normally turned on in May and off in October. The default uses only records the City marked open (status 1). Each stop shows the posting date, which can be much older than the export. A summer flag is no assurance of winter service. The inventory option includes closures (0) and alerts (2) for planning. No Toronto record qualifies for the year-round filter. Dog-only fountains and generic taps are excluded. Combined units qualify if they include a drinking fountain or bottle filler. Washroom coverage is Vancouver-only.

Contains information licensed under the [Open Government Licence – Toronto](https://open.toronto.ca/open-data-licence/). [Parks Drinking Fountains](https://open.toronto.ca/dataset/parks-drinking-fountains/) supplies points and posted statuses. Shared edges of the 25 [City Wards](https://open.toronto.ca/dataset/city-wards/) cancel to form the outline. Internal seam slivers under one square metre are ignored. The collector stops for review if larger separate rings appear. Points retain separate locations even where the City repeats an asset number.

Run `python3 scripts/toronto.py` to refresh Toronto alone during development. The scheduled refresh validates both cities before publication. If either download fails the last successful deployment stays online. [Toronto status](https://coolcode.ca/lastrefill/toronto-status.json) has its own retrieval date, source dates and count. The existing status file remains Vancouver-only.

## Sources and refresh

Contains information licensed under the [Open Government Licence – Vancouver](https://opendata.vancouver.ca/pages/licence/). City of Vancouver sources: [drinking fountains](https://opendata.vancouver.ca/explore/dataset/drinking-fountains/), [public washrooms](https://opendata.vancouver.ca/explore/dataset/public-washrooms/), [city boundary](https://opendata.vancouver.ca/explore/dataset/city-boundary/) and [bikeways](https://opendata.vancouver.ca/explore/dataset/bikeways/). The sample comes from 16 connected, identified bikeway segments. It is a route illustration independent of temporary street and park closures.

The daily refresh downloads complete exports and validates their catalogue counts, boundary continuity and sample route connections before publishing. The site builds offline from the committed snapshot. Run `python3 scripts/refresh.py` to refresh, `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests`, and `python3 scripts/build.py`. The browser smoke check is `python3 tests/browser_smoke.py` with Chromium and the test dependencies installed.

<!-- schedule-reliability -->
## Schedule reliability

Public GitHub repositories can have scheduled workflows disabled after 60 days of inactivity. A separate weekly [schedule guard](.github/workflows/schedule-guard.yml) calls GitHub's enable-workflow API for an explicit list of refresh workflows and itself. It can restore workflows disabled for inactivity, preserves manually disabled workflows, and runs independently of collection failures.

The separate schedule guard remains a mitigation, not a scheduling guarantee. The independent [CoolCode refresh watchdog](https://github.com/jsdyer/jsdyer.github.io/blob/main/services/refresh-watchdog/README.md) is maintained in GitHub and uses the generated workflow and freshness registry; do not maintain another target list here. Using it requires installation on a Linux server and GitHub credentials with access to this repository. A generated target does not prove that a private server has adopted it; verify the installed service's report. The guard does not collect data, create dummy commits or change source/check timestamps. Successful collection and published data freshness still need monitoring.
<!-- /schedule-reliability -->

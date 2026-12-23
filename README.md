# When a border crossing shuts

Live page: https://sanh2o.github.io/border-crossing-backup/

Three Canada–US truck crossings were blocked in February 2022. This study measures where the trucks went, and which crossings have no proven backup today.

## Findings
- About 14,200 trucks a day enter the United States from Canada; 59% use Detroit, Port Huron or Buffalo.
- Other crossings in the region took 13–67% of Detroit's missing trucks, 27–70% of Coutts's and 14–53% of Emerson's.
- Del Bonita, Alberta, went from about 99 trucks a month to 1,922 in February 2022.
- Port Huron, Blaine, Emerson, Lacolle and Coutts would leave the most trucks without proven room within three hours. Detroit and Buffalo have more than one truck bridge and are left out of that table.

## Run
    python3 scripts/fetch.py      # US truck counts (public)
    python3 scripts/drive.py      # drive times, one request to the public OSRM server
    python3 scripts/analyse.py    # results/ and web/data/
    python3 tests/recount.py && node --test tests/
    python3 -m http.server -d web

## Limits
Counts are monthly and only cover trucks entering the United States. No goods values: the US Census service now needs a key and the BTS freight page refuses scripts. Canada's published wait-time file gives only a monthly service-standard percentage, so it is not used on the page. "Proven room" is a crossing's busiest month since 2015 minus its traffic now; it ignores opening hours, weight limits and staff. Crossing coordinates were placed by hand.

## Sources and licence
US Bureau of Transportation Statistics border crossing data; OpenStreetMap contributors (ODbL) through OSRM; Parliament of Canada and RCMP for dates; Geotab and phys.org for the toll and new bridge. Code MIT, text CC BY 4.0.

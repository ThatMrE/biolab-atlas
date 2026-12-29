# Global Biolab Atlas

Interactive world map of places where you can rent, borrow, or share lab space: community labs, incubators, coworking labs, science parks, and cloud labs. Each entry shows how to join, who can join, a contact, and a monthly price or an estimate.

**Sources:**
- Survey of operator pages, brochures, and price lists, December 2026
- HTGAA global nodes (htgaa.org)
- DIYbio.org local labs list
- DIYbiosphere
- Biopunk Lab global map

**Current dataset:** 1,300 labs in 78 countries, with 273 sourced prices. The [report](reports/Global%20wet%20lab%20space%20directory.md) explains the findings.

## Netlify deploy

The site is `index.html` plus `netlify.toml`. There is no build step and no env vars.

1. In Netlify, connect this repo (Project configuration → Build & deploy → Link repository). Leave the build command empty and keep the publish directory as `.`.
2. Turn on **Forms → Enable form detection**, then redeploy. Without detection, the submit form accepts nothing.
3. Every push to `main` then deploys. A drag-and-drop of the repo folder also works.

## Submissions

The **Submit** tab is a Netlify form named `lab-submission`. Each submission goes to the Netlify dashboard under **Forms → lab-submission**. Fields: name, city, country, url, desc, founded, region, type, price, join, lab_contact, capabilities, email (optional), plus the lat/lng from the geocoder. A hidden honeypot field (`bot-field`) and Akismet filter spam.

The submitter also sees their lab on their own map at once (kept in `localStorage`). Other visitors see it only after you add it to the lab data.

To get an email for each submission, set it in Netlify: **Forms → Form notifications → Add notification → Email notification**.

To publish a submission, copy it into `data/labs.json` and push.

## Editing the lab dataset

The lab list lives in `data/labs.json`. Each lab sits on its own line, so a diff shows one line for each change. To edit:

1. Find the lab by name, or copy a line to add a new one.
2. Change the fields.
3. Run `python3 .github/checks/check_data.py`. The same check runs on each pull request.

Required: `name`, `city`, `country`, `region`, `lat`, `lng`, `type`, `status`, `sources` (array)

Optional:

| Field | Meaning |
|---|---|
| `operator`, `admin`, `address` | Who runs it, the state or province, the street address |
| `geo` | `"city"` when the point marks the city and not the building |
| `url`, `applyUrl`, `email`, `phone` | Website, sign-up page, and contacts |
| `desc`, `join`, `who` | What it is, how to get in, who can join |
| `price` | The headline price, see below |
| `priceList` | Every price we found: `text`, `url`, `year` |
| `bsl`, `capabilities`, `benches`, `sqft` | What the lab holds |
| `minTerm`, `founded` | Shortest stay, opening year |
| `lastSeen`, `statusEvidence`, `refs` | The evidence for the status |

Valid values:

- `type`: `community-lab`, `coworking-lab`, `incubator`, `university-incubator`, `accelerator`, `science-park`, `shared-facility`, `cloud-lab`
- `status`: `active`, `uncertain`, `dormant`, `dead`
- `sources`: `HTGAA`, `DIYbio`, `DIYbiosphere`, `Biopunk`, `Recent`, `Community`, `Survey`
- `region`: `USA-EAST`, `USA-WEST`, `Americas`, `Europe`, `Asia`, `Africa`, `Oceania`
- `capabilities`: `benches`, `private-labs`, `offices`, `tissue-culture`, `bsl2`, `chemistry`, `fermentation`, `food`, `microscopy`, `automation`, `vivarium`, `gmp`

Leave out the email address of a named person. Use a shared inbox or the sign-up page.

## Prices

`price` holds US dollars for one month: `lo`, `hi`, `unit`, `basis`, `year`.

- `unit`: `bench`, `half-bench`, `membership`, `private-lab`, `desk`, or `lab-area` (200 sq ft of lab, about one bench and its floor)
- `basis` tells you where the number comes from:
  - `published`: the operator prints it
  - `reported`: a directory or a news story prints it
  - `derived`: the published rent for 200 sq ft
  - `estimate`: the lab prints no price, so this is the range for similar spaces in the same market

An estimate also has `from`, for example `"17 priced spaces in US hub cities"`. With six or more prices, the range is the middle half. With three to five, it is the full range. With fewer, there is no estimate. When a lab gives you a real price, replace the estimate and add a `priceList` entry with the link.

Other currencies use the European Central Bank rates of 28 December 2026.

## Geocoding new entries

The submission form converts city/country into lat/lng with OpenStreetMap's Nominatim service. Their usage policy asks for ≤1 request/second. Nominatim sometimes blocks whole networks. When Nominatim refuses or takes more than 6 seconds, the form asks the Open-Meteo geocoding API instead.

Open-Meteo searches by city name only, so the form keeps the first result in the country the submitter typed. Common short names (USA, UK, Korea) map to country codes in `COUNTRY_CODES` in `index.html`. If no result matches the country, the submission still goes through with an empty lat/lng, and you place the lab by hand.

## Aesthetic

Biopunk dark theme: Space Mono + Syne, acid green (#00ff41) + orange (#ff6b00), scanline overlay, inverted dark map tiles. Edit `:root` CSS variables at the top of the file to retheme.

## Files

The site is one page, `index.html`, and one data file, `data/labs.json`. `biolab-atlas_1.html` was an older copy of that page, so we removed it. `netlify.toml` redirects old file names to `/`.

## Performance

Map CSS sits in the page. The map libraries use `defer`. The page requests map tiles first, then fetches `data/labs.json` and draws markers. Fonts load after the first tiles, so font files do not block the map.

## Security headers

`netlify.toml` sets these headers on each response:

- `X-Frame-Options`
- `X-Content-Type-Options`
- `Referrer-Policy`
- `Permissions-Policy`

## License

The code is MIT. See `LICENSE`.

Map tiles come from OpenStreetMap contributors. City positions come from GeoNames (CC BY 4.0). Space Mono and Syne use the SIL Open Font License. Leaflet uses BSD-2-Clause. Leaflet.markercluster uses MIT. Copies of those licenses are in `fonts/` and `vendor/`.

# Global Biolab Atlas

Interactive world map of community biotech, DIYbio, and open science labs.

**Sources:**
- HTGAA global nodes (htgaa.org)
- DIYbio.org local labs list
- Biopunk Lab global map
- Web research for labs founded 2023+

**Current dataset:** 142 labs across 7 regions and 40 countries.

## Netlify deploy

The site is `index.html` plus `netlify.toml`. There is no build step and no env vars.

1. In Netlify, connect this repo (Project configuration → Build & deploy → Link repository). Leave the build command empty and keep the publish directory as `.`.
2. Turn on **Forms → Enable form detection**, then redeploy. Without detection, the submit form accepts nothing.
3. Every push to `main` then deploys. A drag-and-drop of the repo folder also works.

## Submissions

The **Submit** tab is a Netlify form named `lab-submission`. Each submission goes to the Netlify dashboard under **Forms → lab-submission**. Fields: name, city, country, url, desc, founded, region, capabilities, email (optional), plus the lat/lng from the geocoder. A hidden honeypot field (`bot-field`) and Akismet filter spam.

The submitter also sees their lab on their own map at once (kept in `localStorage`). Other visitors see it only after you add it to the lab data.

To get an email for each submission, set it in Netlify: **Forms → Form notifications → Add notification → Email notification**.

To publish a submission, copy it into the lab JSON in `index.html` and push.

## Editing the lab dataset

The lab list lives in `index.html` as a JSON array. To edit:

1. Find `id="lab-data"` in the file
2. Edit, add, or remove entries in that JSON array
3. Each entry needs: `name`, `city`, `country`, `region`, `lat`, `lng`, `sources` (array)
4. Optional: `url`, `desc`, `founded`, `status` (e.g. `"dormant"`)

Optional: `capabilities` (array): `tissue-culture`, `bsl2`

Valid `sources` values: `HTGAA`, `DIYbio`, `Biopunk`, `Recent`, `Community`
Valid `region` values: `USA-EAST`, `USA-WEST`, `Americas`, `Europe`, `Asia`, `Africa`, `Oceania`

## Geocoding new entries

The submission form converts city/country into lat/lng with OpenStreetMap's Nominatim service. Their usage policy asks for ≤1 request/second. Nominatim sometimes blocks whole networks. When Nominatim refuses or takes more than 6 seconds, the form asks the Open-Meteo geocoding API instead.

Open-Meteo searches by city name only, so the form keeps the first result in the country the submitter typed. Common short names (USA, UK, Korea) map to country codes in `COUNTRY_CODES` in `index.html`. If no result matches the country, the submission still goes through with an empty lat/lng, and you place the lab by hand.

## Aesthetic

Biopunk dark theme: Space Mono + Syne, acid green (#00ff41) + orange (#ff6b00), scanline overlay, inverted dark map tiles. Edit `:root` CSS variables at the top of the file to retheme.

## Files

The site is one page, `index.html`. `biolab-atlas_1.html` was an older copy of that page, so we removed it. `netlify.toml` redirects old file names to `/`.

## Performance

Map CSS sits in the page. The map libraries use `defer`. The page requests map tiles first, then reads the lab JSON and draws markers. Fonts load after the first tiles, so font files do not block the map.

## Security headers

`netlify.toml` sets these headers on each response:

- `X-Frame-Options`
- `X-Content-Type-Options`
- `Referrer-Policy`
- `Permissions-Policy`

## License

The code is MIT. See `LICENSE`.

Map tiles come from OpenStreetMap contributors. Space Mono and Syne use the SIL Open Font License. Leaflet uses BSD-2-Clause. Leaflet.markercluster uses MIT. Copies of those licenses are in `fonts/` and `vendor/`.

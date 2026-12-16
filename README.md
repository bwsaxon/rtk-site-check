# RTK site check: self-hosted version

This is the same app as the Claude artifact. When it is served over **https** from your own server, three features that the Claude viewer blocks start working:

- **Use my location** reads the phone's GPS.
- **Street addresses** are looked up through OpenStreetMap Nominatim. If that lookup fails, the app falls back to the ZIP or city center.
- **Street basemap** loads from OpenStreetMap tiles under the base-station rings.

It also **installs to a phone home screen**: open it in Safari or Chrome and choose Add to Home Screen. The station check works with no signal after the first visit. Map tiles and address lookups still need a connection.

## Files

| File | Purpose |
|---|---|
| index.html | The app. Station, office and ZIP data are embedded in the file, so it runs as one file. |
| sw.js | Offline cache |
| manifest.webmanifest, icon.svg | Home-screen install |
| update_stations.py | Refreshes the stations from a new RTKdata KMZ |

## Hosting

Any static host works: an IIS or Apache folder, SharePoint (if it serves .html), GitHub Pages, Netlify or Azure Static Web Apps. It must be served over **https**, because GPS and offline mode need it. Opening index.html straight from disk works, but without GPS or offline mode.

## Updating base stations

```
python3 update_stations.py "RTKdata_Base_Station_Geofences_new.kmz" index.html
```

After updating, change `rtk-check-v1` in sw.js to `rtk-check-v2` so installed phones fetch the new data.

## Notes

- **Precision model:** 8 mm + 1 ppm horizontal and 15 mm + 1 ppm vertical, RMS (Trimble R12i spec). Base positions in the KMZ are rounded to about 1 km.
- **Address lookups:** Nominatim's free service asks for light use, which is fine for crew lookups. For heavy use, switch the URL in `geocode()` to a paid geocoder.
- **Carrier coverage:** each check reads FCC Broadband Data Collection tiles (AT&T, T-Mobile, Verizon; 4G LTE and 5G; data as of June 30, 2026) for the site and about 1.5 km around it. The tile address is the `BDC_BASE` constant in index.html. When the FCC data is refreshed, change that constant and `BDC_DATE`, then bump the sw.js cache name.
- **Reliability ratings:** Strong means the site is covered and at least 90% of the area within 1.5 km is too. Good means the site is covered and at least 60% of the area. Spotty means the site is covered but less of the area. Nearby only means the site isn't covered but at least 30% of the area is. 4G LTE and 5G 7/1 both count, because NTRIP needs only a few kbps.
- **Alaska:** T-Mobile has no Alaska file and Verizon has no Alaska 5G file, so the app shows those as unknown, not as no coverage.
- **If the tiles can't be reached:** the app falls back to a population-density estimate and says so.

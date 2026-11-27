# SomeSights Walk

Pick a starting point, a round-trip distance and the kinds of places you like. The app
chooses one place at random from the Somerville Sights map (https://bit.ly/somesights)
that you can walk to and back in about that distance, and draws the walking route.
You choose how much it tells you: everything, the category only, or nothing (mystery).
Press **Start walking** and it reveals the place when you get within about 40 m.

Live at https://erichaines.com/somewalk/

## Files

- `index.html`: the app.
- `places.js`: the places, made from the map by `build_places.py`.
- `photos/`: one small photo per place (about 78 MB). **Not in this repository**:
  run `python build_places.py --photos` to create it. Without it the app works but
  shows no photos.
- `build_places.py`: refreshes `places.js` (and `photos/`) from the live map.

## Running it

- **On a computer:** open `index.html` in a browser. Location works in Chrome and Edge;
  otherwise click the map or search for an address.
- **On a phone:** browsers only share your location with https sites, so put the
  folder on any web host (your own site, GitHub Pages, Netlify) and open it there.

## Updating the places

```
python build_places.py --photos
```

This downloads the map again. Photos already saved are kept; only new ones are fetched,
and photos of places removed from the map are deleted. Photo files are named after the
place, so after a refresh only `places.js` and any new photos need uploading.
Leave out `--photos` to update text only. Photos need Pillow (`pip install pillow`).

## Services used (free, no keys)

- Walking routes: FOSSGIS OSRM, routing.openstreetmap.de (foot profile).
- Address search: Nominatim (OpenStreetMap).
- Map tiles: OpenStreetMap. Fine for personal use; for heavy public use, switch to a
  tile provider with a key, per the OSM tile usage policy.

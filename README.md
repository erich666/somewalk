# SomeSights Walk

Pick a starting point, a round-trip distance and the kinds of places you like. The app
chooses one place at random from the Somerville Sights map (https://bit.ly/somesights)
that you can walk to and back in about that distance, and draws the walking route.

Live at https://erichaines.com/somewalk/, shorter yet URL https://bit.ly/somewalk

Bugs? Suggestions? Places I should add (or subtract, because they're gone)? Write me at
[erich@acm.org](mailto:erich@acm.org)

And if your like local maps, [here's my list](https://erichaines.com/lflmap.html#maps).

## How to use it

Set the options in the left-hand panel (on a phone, below the map), then press
**Find me a walk**.

- **Start from:** click your starting point on the map, press **Use my location**, or
  type in the search box and press **Find**. Search looks through the map's places by
  name first (so "koi pond" finds the Koi pond), then Somerville streets and addresses;
  results outside Somerville are left out. If several match, pick one from the list.
  You can also drag the start marker on the map.
- **Round trip:** the total distance to walk, from half a mile to 8 miles.
- **Kinds of places:** tick any of the map's 8 layers (**Select all** / **Clear**).
  Places that are no longer there (the map's tiny-dot icon, or names like GONE, REMOVED
  or DEMOLISHED) are left out unless you tick **Include places that are gone**.
- **How much to tell me:**
  - **Everything:** the place's name, photo and description.
  - **Category only:** just its kind, such as "Historical".
  - **Mystery:** only a "?" pin and the route.
- **Way back:**
  - **A different way:** avoids retracing your steps. If the routing service's own
    alternatives mostly retrace the way out, the app routes home through a point off to
    one side, and says how much of the route is still shared. This can make the walk a
    little longer than asked.
  - **The same way:** back along the route you came.
- **Sights along the way:** **None** to **5** other places of your chosen kinds that the
  route passes, numbered in walking order and shown according to **How much to tell me**.

### The walk card

After **Find me a walk**, the map shows the route (solid line there, dotted line back)
and a card describes the walk: round-trip distance, walking time, and the sights along
the way. Its buttons:

- **Start walking:** follows your position. The destination is revealed, and each sight
  along the way is ticked off, when you get within about 40 m. **Stop tracking** turns
  this off.
- **Another place:** picks a different walk with the same settings.
- **Peek** / **Hide again** (Category only and Mystery): shows or hides the answers.
- **Open in Google Maps:** a round trip through the sights and the destination, in
  order. Google picks its own streets, so its route can differ a little from the app's.

Settings and recent destinations are remembered in your browser, and recent
destinations are avoided so you see new places.

## Files

- `index.html`: the app.
- `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`: the walking icon for browser tabs and phone home screens.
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

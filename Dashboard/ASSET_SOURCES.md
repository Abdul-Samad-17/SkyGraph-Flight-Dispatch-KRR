# Dashboard assets

The dashboard is an original code-native interface using HTML, CSS, JavaScript and inline SVG icons. It has no CDN dependency, map-tile account, tracking or remote font requirement. System Aptos/Segoe UI fonts fall back to the platform sans-serif font.

`assets/world.geojson` is a local snapshot of Natural Earth's 1:110m country polygons, downloaded on 28 November 2026 from the [Natural Earth vector repository](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_admin_0_countries.geojson). Natural Earth data is [public domain](https://www.naturalearthdata.com/about/terms-of-use/). Borders provide geographic context only, not aviation navigation data. Route intersections use the project's own lon/lat geometry, not these country borders.

The route map displays actual project airports, segments, fictional active constraint polygons and engine-calculated paths. It is a schematic equirectangular projection, not an operational aviation chart. All numerical metrics and query results come from the Python API and saved experiment outputs.

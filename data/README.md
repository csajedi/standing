# The evidence

Four files of public data about the Alto Mayo Protected Forest. They were fetched on 4 and 5
December 2026 by the first draft and are carried over as they are. Nothing in them is ours.

| File | What it is | Where it came from |
|---|---|---|
| `park.geojson` | The park's boundary: one polygon, record BP06. | SERNANP, `geoservicios.sernanp.gob.pe/arcgis/rest/services/sernanp_visor/servicio_descarga/MapServer/1` |
| `park_service_2026.geojson` | The 336 clearings the park service reviewed in the park in 2026. | SERNANP, `geoservicios.sernanp.gob.pe/arcgis/rest/services/monitoreo_en_anp/sernanp_peru_0304/MapServer/0` |
| `hansen_loss.npz` | Every 30 m pixel inside the park lost in 2021 to 2025: 10,736 pixels, 822.0 ha. | Hansen global forest change 2025 v1.13, tile 00N 080W, `storage.googleapis.com/earthenginepartners-hansen/GFC-2025-v1.13/` |
| `gladl_daily.npz` | UMD's GLAD Landsat alerts for the park as published on each of 80 days, 2 September to 4 December 2026: 2,630 pixels ever flagged. | One folder per day under `storage.googleapis.com/earthenginepartners-hansen/GLADalert/C2/2026/`, tile 080W 10S 070W 00N |

The fields of each file are described at the top of the module that reads it, under
`standing/sources/`.

## What is owed

- **A fetcher.** The first draft's script is not carried over. A new one is owed, and its test
  is that it produces these same files.
- **The licences.** Check each publisher's terms before this repository is made public.

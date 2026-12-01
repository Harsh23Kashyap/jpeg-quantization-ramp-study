# website

The study site: one static page built with Vite and TypeScript, no framework.

- `index.html`, `src/`: page and code (table grids, comparison, scan playback, export).
- `build/project_data.py`: writes `public/data.json` from validated results only.
- `build/check_projection.py`: compares every field in `dist/data.json` with claims.json, results/ and the table code.
- `tools/check_export.py <record.json>`: checks an exported comparison record against `dist/data.json`.

```
npm ci
npm run build      # writes dist/
npm run check
npm run preview    # serves dist/ on 127.0.0.1
```

`SITE_BASE` sets the path the host serves the site under (default `./`).

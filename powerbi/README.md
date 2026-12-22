# Australia's railways in Power BI

1. **Get data, Text/CSV**: `data/km_by_year.csv`, `data/coverage.csv` and `data/sections.csv`.
2. A **Line chart** of `year` against `km_in_use` and `km_closed` shows the rise and the closures.
3. A **Clustered column chart** of `state` against `km_on_this_map` and `official_km`, with `year` as a slicer, shows the check by state. Filter out the state `Australia`, which is the total.
4. An **Azure Maps** visual takes `data/australia-railways.geojson` as a reference layer.

## Measures

```
In use (km) = MAX ( km_by_year[km_in_use] )
Closed (km) = MAX ( km_by_year[km_closed] )
Sections = COUNTROWS ( sections )
```

With no filter, `In use (km)` reads 43965, `Closed (km)` 22500 and `Sections` 1197.

# Australia's railways, opened and closed, year by year

Every railway in Australia with a dated opening, 1854 to 2026, as 1,197 sections joined to mapped track. **Live version, with the video:** [getplotlay.com/showcase/australia-railways-by-year](https://www.getplotlay.com/showcase/australia-railways-by-year/)

![Australia in 2026: railways in use in gold, closed lines in red](visuals/today_16x9.jpg)

[![Open in Plotlay](https://img.shields.io/badge/Open_in-Plotlay-1d4f91)](https://app.plotlay.io/?example=australia-railways-by-year&as=client)

## The numbers

| | On this map | Official |
|---|---:|---:|
| In use, 1901 | 21,381 km | 21,808 km |
| In use, 1942 | 43,957 km | 45,000 km |
| In use, 2026 | 30,190 km | 31,311 km |
| Closed by 2026 | 22,500 km | |

![Kilometres in use and closed by year](visuals/length_16x9.png)

By state, in `data/coverage.csv`:

| State | Map 1942 | Official 1942 | Map 2026 | Official 2026 |
|---|---:|---:|---:|---:|
| New South Wales | 10,210 | 9,970 | 6,668 | 6,789 |
| Victoria | 7,147 | 7,710 | 3,836 | 4,150 |
| Queensland | 10,461 | 10,863 | 7,555 | 7,682 |
| South Australia | 6,113 | 6,213 | 2,885 | 2,904 |
| Western Australia | 8,098 | 8,228 | 6,920 | 7,474 |
| Tasmania | 1,154 | 1,220 | 631 | 614 |
| Northern Territory | 766 | 788 | 1,687 | 1,690 |
| Australian Capital Territory | 7 | 8 | 7 | 8 |

The 1919, 1960, 1977 and 1980 official figures count government lines only.

## What counts as a railway here

In: public railways, the Pilbara iron ore lines, and a few council and company lines that carried the public. Out: city trams, sugar cane tramways, private timber lines and most colliery branches.

A line counts as open while any train ran. Where services stopped and the line was never formally closed, the year is when trains stopped. Heritage trains on a line that had already closed do not reopen it. Short closures and reopenings are not all recorded.

## How it was made

1. **Dates.** Sectional opening and closing dates, one row a section, in `data/sections-source/<state>.txt`, with the source of each.
2. **Track.** Geoscience Australia's rail lines first, OpenStreetMap's open and closed lines where it has none (`scripts/net.py`).
3. **Joining.** Each section's ends are found by name and the track is walked between them (`scripts/sections.py`). About 990 km with no mapped track is drawn straight between stations and marked so.
4. **Lengths.** Each piece of track counts once, double track included, and is checked by state against official figures (`scripts/final.py`).

A date written `1914..1915` means the opening or closing fell between those years; `1957..` means last recorded in use in 1957 and closed at a date not found; `~1995` means about. About a quarter of the length is dated to a year, not a day.

## Files

| File | What |
|---|---|
| `data/australia-railways.geojson` | The lines: name, section, state, opened, closed, source of dates, where the geometry is from, km (ODbL) |
| `data/sections.csv` | The dated sections and the source of each |
| `data/km_by_year.csv` | Kilometres in use and closed, every year |
| `data/coverage.csv`, `data/official.json` | The check against official lengths by state |
| `data/sections-source/` | The tables the lines are built from |
| `scripts/` | Downloads and the build (Python 3.12, numpy, scipy, shapely). The downloads go in `raw/`, not copied here |
| `notebook.ipynb` | Length by year, by state, and the lines that closed first |
| `powerbi/README.md` | A Power BI guide |

## Read it carefully

- Track is where it is mapped now. Later deviations stand in for some first alignments.
- The 2026 shortfall is mostly in Western Australia (93% of the official length) and Victoria (92%): mine spurs and freight connections with no opening date found are left out.
- Corrections with a source are welcome as issues.

## Sources and licences

See `NOTICE`, `LICENSE` (code, MIT) and `LICENSE-DATA` (lines ODbL 1.0, tables CC BY 4.0).

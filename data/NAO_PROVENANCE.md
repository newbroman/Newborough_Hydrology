# `data/nao/nao_hurrell_station_seasonal.txt`: provenance and licence

Hurrell's station-based seasonal North Atlantic Oscillation index, read by Script 39c for its winter (DJF) NAO
candidate (question register SQ-12; changelog 2026-12-29a). **Held in the private repository and not redistributed
here** (CLAUDE.md section 4g: "A new external input goes there too"); a re-runner downloads it from the source below
and puts it at `data/nao/nao_hurrell_station_seasonal.txt`. This note is public so that the input is declared where the
code that reads it is.

## Source

| | |
|---|---|
| **Dataset** | Hurrell, J. and National Center for Atmospheric Research Staff (eds.), *The Climate Data Guide: Hurrell North Atlantic Oscillation (NAO) Index (station-based)* |
| **URL** | `https://climatedataguide.ucar.edu/sites/default/files/2022-03/nao_station_seasonal.txt` |
| **Method** | Hurrell, J.W. (1995) Decadal trends in the North Atlantic Oscillation: regional temperatures and precipitation. *Science* 269, 676–679. doi:10.1126/science.269.5224.676. The normalised sea-level pressure difference, Lisbon (Portugal) less Stykkisholmur/Reykjavik (Iceland) |
| **Downloaded** | 2026-12-29, by an NRG coordinator session (curl through the session's proxy) |
| **File held** | 12,132 bytes; sha256 `71d2b84cb68ab3e96a8cc1ef4e63ccc85dca83480b6a0714ef8222ad05b62365` |
| **Licence** | Not checked against a stated licence; the Climate Data Guide asks that the index be cited as above. Kept private until it is checked |

## Format and convention

A two-line header (title; the twelve three-month seasons `DJF JFM … NDJ`), then one row per year from 1865, values
to one decimal, `-999.` for a season not yet available (the file's last complete DJF is 2020). **The DJF value in the
row for year Y is December of Y−1 with January and February of Y** (the year of the January): the strong positive
winter 1988/89 is the 1989 row (+3.4) and the strongly negative winter 2009/10 the 2010 row (−5.2). Script 39c reads
the DJF column only, for the calendar year it scores.

## Cross-check

The CRU monthly NAO index (Jones et al. 1997; `https://crudata.uea.ac.uk/cru/data/nao/nao.dat`, downloaded the same
day, sha256 `4343687aacc9fdb4c1d3a1b2be7ec3e5bdb4955d272b20c9df251be35bc5993b`, not held) was read only to confirm the
year convention above; it is not used by the pipeline.

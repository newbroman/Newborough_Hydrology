# UKCP18 per-sample seasonal factors — provenance, licence and derivation

Published here on 2026-12-23 (changelog 2026-12-23c, D-383 (5); Martin Hollingham: "yes, publish the UKCP 18-factor
file and its derivation scripts"). Derived on 2026-12-20 (D-382). This public copy is canonical from 2026-12-23.

## The file

`ukcp18_b8110_sample_factors.csv` has one row per (epoch, sample): 2 epochs × 3,000 = 6,000 rows. Each value is a
multiplier on the modern climatology the pipeline scales (`outputs/01_climate.csv`, 2005-04 to 2026-02). Script
50b reads it (`paths.UKCP18_SAMPLE_FACTORS`, its method pass). The headline factors in
`src/utils/config.py` (`UKCP18_SCENARIOS`) are the 50th percentiles of `sP_w`, `sP_s` and the
`thornthwaite_I_baseline` PET columns.

SHA-256 of the CSV: `6fb7bb9d1adc826431ae10f895f3c708b88c4e2ae3dd69a963652b1e590a3ce4`

- **Source:** UKCP18 probabilistic land projections, `land-prob/uk/country/rcp85/sample/b8110/30y/<var>/mon/latest/`
  on the CEDA archive (`https://dap.ceda.ac.uk/badc/ukcp18/data/`), **version v20220425**, region **Wales**, RCP8.5,
  3,000 joint samples. Variables: `prAnom`, `tasAnom`, `tasmaxAnom`, `tasminAnom`, `hussAnom`, `rsdsAnom`.
- **Baseline:** b8110 (1981–2010). **Epochs:** 2050s = Dec 2039 to Nov 2069, 2080s = Dec 2069 to Nov 2099 (30-year
  slices, one Dec–Nov block of 12 months per decade, picked by block index and checked against the files' `year`
  variable, because `time_bnds` do not decode cleanly with a standard calendar).
- **Windows:** winter (`_w`) = Nov–Mar, summer (`_s`) = May–Sep (`config.WINTER_WET_CLIMATE_MONTHS`,
  `SUMMER_DRY_CLIMATE_MONTHS`). Monthly anomalies are weighted by each method's own monthly baseline (P by monthly P,
  PET by that method's monthly PET). The samples are joint across months and variables, so each sample gives a
  Nov–Mar and a May–Sep change and the percentiles are taken afterwards.
- **Columns:**
  - `sP_w`, `sP_s`: rainfall;
  - `sPET_*_thornthwaite_I_baseline`: the pipeline's Thornthwaite (`01_data_prep.thornthwaite_pet_m`) on the
    warmed RAF Valley temperature, with the trailing 12-month heat index held at its observed series;
  - `sPET_*_thornthwaite_I_recomputed`: the same, with the heat index recomputed from the warmed temperatures;
  - `sPET_*_oudin`: Oudin et al. (2005);
  - `sPET_*_pm`: FAO-56 Penman–Monteith on the MIDAS Valley daily data (`data/midas_weather/`), with temperature,
    specific humidity and shortwave perturbed and wind held at its observed climatology (UKCP18's probabilistic
    product has no wind and no PET).
- **Caveats:** the anomalies are the Wales country mean, not Anglesey; each month's anomaly is applied as a uniform
  shift (temperature) or scaling (rainfall, humidity) of every day, with no change in day-to-day variability;
  Penman–Monteith's baseline is 2005–2023 (the MIDAS span), the other methods' 2005-04 to 2026-02.

## Licence

UKCP18 data are © Crown copyright, Met Office, and are used under the **Open Government Licence v3.0**
(`https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/`). Attribution: "Contains public sector
information licensed under the Open Government Licence v3.0." The factor file and the CSVs in `derivation/` are
derived from that data and are published under the same licence. The scripts in `tools/ukcp18/` are under the
repository's MIT licence (`LICENSE`).

## The inputs (not published)

The CEDA NetCDF files are not in this repository. `URLS.txt` lists every file the scripts read (the CDF files for
the b6190, b8100 and b8110 baselines, which `rederive.py`'s comparison tables use, and the joint-sample files for
b6190 and b8110), and `SHA256SUMS` gives the SHA-256 of each as downloaded on 2026-12-20. Downloading needs a
(free) CEDA account. The factor file itself depends only on the six b8110 joint-sample files:

```
e6b96339761d3f7ba7fcdd6d7cb64c413f6b709d834e1013b8f18e264e105964  sample/hussAnom_rcp85_land-prob_uk_country_sample_b8110_30y_mon_20091201-20991130.nc
499bac8aca5814ebc6c864c5540568c5ec61fd3f87d43eacec5bcad3ab7b8d4b  sample/prAnom_rcp85_land-prob_uk_country_sample_b8110_30y_mon_20091201-20991130.nc
b8f1a5c2041838c7742faacdfbc23ee39f62f68da28f822272fb0a3968a37f89  sample/rsdsAnom_rcp85_land-prob_uk_country_sample_b8110_30y_mon_20091201-20991130.nc
cc071a73b66dbd3860fd7312116910a2c535fcbaee6389fd20f77477bcc67fcc  sample/tasAnom_rcp85_land-prob_uk_country_sample_b8110_30y_mon_20091201-20991130.nc
4afd241a18fc2d360a41fc2d1577d7019f7cb2d44c47a81e9622198acc0776ea  sample/tasmaxAnom_rcp85_land-prob_uk_country_sample_b8110_30y_mon_20091201-20991130.nc
ab4ab30f9aaed177da783915695e3bdacd159b9f8615f54bd689ea8e092d10b2  sample/tasminAnom_rcp85_land-prob_uk_country_sample_b8110_30y_mon_20091201-20991130.nc
```

## Reproducing it

Download the files in `URLS.txt` into one folder (any layout; it is read recursively) and check them against
`SHA256SUMS`. Then, from the repository root:

```bash
export NRG_UKCP18_NC_DIR=/path/to/the/nc/files     # required by step 1
# export NRG_UKCP18_WORK=...                       # intermediates; default scratch/ukcp18_derivation/
python3 -m pip install --target /tmp/nc4 netCDF4   # outside the pipeline venv, which has no NetCDF reader
PYTHONPATH=/tmp/nc4 python3 tools/ukcp18/extract_ukcp18.py   # 1. Wales series -> ukcp18_wales.npz
venv/bin/python3 tools/ukcp18/rederive.py                    # 2. multipliers; joint_res.pkl
venv/bin/python3 tools/ukcp18/project_fall.py                # 3. per-well coefficients from Script 50b's E7
venv/bin/python3 tools/ukcp18/thornthwaite_future.py         # 4. Thornthwaite on projected temperature
venv/bin/python3 tools/ukcp18/sample_factors.py              # 5. writes ukcp18_b8110_sample_factors.csv
```

Steps 2–5 run under the pipeline's venv after a pipeline run (they read `outputs/01_climate.csv`, Script 03's
master data and the committed RAF Valley and MIDAS inputs). They write the small CSVs to `derivation/` and the factor
file here, over the committed copies, so a run that reproduces them leaves `git status` clean. Step 5 checks itself:
the per-sample p10/p50/p90 of every PET column, and the 56-well summer falls (fixed and fitted floor) through
E7's coefficients, reproduce `derivation/pet_methods_side_by_side.csv` to within 2e-6 (the factor file is rounded
to six decimals).

## `derivation/`

The derivation's own tables, as written on 2026-12-20:

| file | written by | what |
|---|---|---|
| `cdf_multipliers.csv` | `rederive.py` | P and T change from the CDF files (each month's percentile, weighted), every baseline |
| `seasonal_files.csv` | `rederive.py` | the CDF seasonal (DJF, JJA) files' p10/p50/p90, for reference |
| `sample_multipliers.csv` | `rederive.py` | p10/p50/p90 over the joint samples of P, T, Oudin and Penman–Monteith |
| `thornthwaite_response.csv` | `rederive.py` | Thornthwaite's seasonal change at the CDF p10/p50/p90 temperature |
| `coef_model_a.csv`, `coef_model_b.csv` | `project_fall.py` | each well's summer fall per unit (factor − 1), fixed and fitted floor |
| `summer_fall.csv` | `project_fall.py` | the summer fall under Oudin and Penman–Monteith, p10/p50/p90 |
| `pet_methods_side_by_side.csv` | `thornthwaite_future.py` | every PET method's factors and summer falls side by side |

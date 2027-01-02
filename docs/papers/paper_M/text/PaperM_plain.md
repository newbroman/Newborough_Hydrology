<!-- GENERATED MIRROR of docs/papers/paper_M/PaperM_plain_v1_33.odt — do not edit. source-sha256=890dfcd8925e7a22 pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

**Forecasting a dune water table: a plain-language guide to the methods paper**

M. Hollingham

January 2027

This guide explains, without equations, a scientific paper about which simple groundwater model to use for forecasting from monthly water levels: *Forecasting a dune water table from monthly dipwell records: why the drainage level should be fitted* (Hollingham, 2026). Its seven sections follow the paper's seven sections, and its numbers come from the same project files as the paper's. Words in bold on first use are explained in the glossary at the end.

**In short.** Four simple models were asked to forecast water levels they had not been shown. The models that forecast well were those in which a high water table drains faster than a low one. The best of them, on the open dune, works out for itself the level the water drains towards. It is good enough with two years of monthly readings. It works less well under the main pine forest, and it ran too wet when it was taken back to a drier decade, so a forecast for a drier climate needs care.

# []{#anchor}1. Introduction

Dune slacks, the damp hollows between sand dunes, are among the richest wildlife habitats on the coast, and they depend on groundwater. How wet a slack is in spring and how far the water falls in summer decide which plants and animals can live there.

At most sites the only record of that groundwater is a set of shallow pipes, called **dipwells**, in which someone measures the water level by hand about once a month. What managers most want from that record is a forecast: how the water table will respond to the coming years, and to a changing climate.

Nobody measures how much rain soaks in, how much water plants draw back up, or how much drains away underground. So the forecast comes from a simple model fitted to the water levels themselves. Such models are usually chosen by how well they fit the record. This paper chooses between them by how well they forecast months they have not seen: recent years held back from the fit, and old readings from earlier decades.

The question behind it is about drainage. It seems natural that water in a dune drains down to some base, such as the sea or a layer of clay. The paper asks what happens to a forecast if the model is told that, and what happens if the model is left to find the level for itself.

# []{#anchor}2. The site and the record

Newborough Warren is a coastal dune system of 865 hectares on Anglesey, partly under pine forest. It has 88 dipwells, read at the end of each month. The paper uses the 66 with the longest records that were still being read in February 2026, and chooses between the models on 43 of them, all on the open dune (Figure 1). Sixteen more stand in the forest, and the models are applied to those afterwards.

![](Pictures/NRG_plain_v1_33_48_08_site_map_open43.png){width="400.00pt" height="410.67pt"}

**Figure 1.** The wells by group. The models are compared on the 43 open-dune wells. Rings mark the 9 wells that were also read in 1989--96, and triangles the three places where Derek Ranwell read the water table in 1951--53.

The models need two things from the weather: rain, and how much water the air could take up from the ground and the plants, which is worked out from temperature. Temperature comes from RAF Valley, 16 km away. Rain varies more from place to place, so it comes from a gauge 6 km away at Llanfaglan, adjusted to the amount that fell beside the warren when there was a gauge there. Before July 1991, when that record starts, RAF Valley's rain is used with the same kind of adjustment.

Three older sets of readings are used as tests. Ranwell's are from 1951--53. The Countryside Council for Wales read some wells in 1989--96, seven dry years. And the present network's own first years, 2005--09, were wet. No model was shown any of them.

# []{#anchor}3. The models and how they are tested

Think of the ground as a bath. Rain tops it up. Sun, wind and plants draw water out from the top. The four models treat both of those in the same way, and differ only in how the bath drains.

-   **The water budget.** The plug is in. Nothing drains, so the bath keeps every month's surplus.
-   **The traditional linear model (TLM).** The bath loses the same amount every month, however full it is.
-   **The fixed-floor model.** The plug is out and the bath stands in a pool. The higher the water stands above the pool, the faster it drains; if it falls below the pool, some comes back in. The level of the pool is chosen beforehand. The paper uses 3.0 m below the ground, just below the deepest reading at any well, and also the level of the sea at high water.
-   **The fitted-level model.** The same bath in the same kind of pool, but the model works out the level of the pool from the well's own record. That is the **fitted level**.

The fitted level is easy to mistake for the bottom of the aquifer. It is not. A well stands on a sloping water table, so groundwater reaches it from higher ground while it loses water to lower ground. The fitted level is the one at which the two are equal.

Every test is a **free run**. The model is set going and then follows the weather alone, working out each month from its own last month and never from the readings. Its score is the **forecast skill**: 1 is perfect, 0 is no better than always quoting the well's average level, and below 0 is worse than that.

There are six tests on months the models had not seen: the modern record split at January 2018 and forecast both ways; how little record will do; the three older sets of readings; and a forecast of 2026 written down before anyone looked at the year's readings.

# []{#anchor}4. Results on the open dune

## []{#anchor}Drainage has to depend on the level

Without drainage, the water budget drifts up and out of the ground. With the same drainage every month, the TLM drifts too: a little too much or too little each month adds up over the years (Figure 2). Its skill on the months it was fitted to is 0.40.

Once drainage depends on the level, the model is pulled back whenever it strays. Skill rises to 0.87 with the floor at 3.0 m and 0.90 with the fitted level. That is the big step. The step from a fixed floor to a fitted level is small.

![](Pictures/NRG_plain_v1_33_39b_05_long_record.png){width="440.00pt" height="353.23pt"}

**Figure 2.** The long record. (a) The four models at one open-dune well, CEH18, run from 1930 on the weather alone, with the readings in black. The water budget climbs above the ground and the TLM sinks far below it, while the two models whose drainage depends on the level stay with the readings. (b) Another well, NW3, averaged over twelve months: the fitted-level model against the readings, old and new. The shaded bands are the periods the paper uses.

## []{#anchor}Forecasting across 2018

Fitted to the years before January 2018 and run over the years after, the fitted-level model has a typical skill of 0.87. Fitted to the later years and run back, it has 0.82. It scores at least 0.60 at every one of the 43 wells, whichever way it is run. The floor at 3.0 m comes close, at 0.85 and 0.80. The TLM fails, at −0.33 and −0.83: at most wells the average level would have been a better forecast.

How deep the floor is set matters. Below about 2 m, the deeper the floor, the worse the forecast (Figure 3 shows the same pattern in the fit). If the wells simply drained to a base far below them, a deep floor should have done as well as a shallow one. It did not.

![](Pictures/NRG_plain_v1_33_48_14_floor_depth_open43.png){width="400.00pt" height="400.00pt"}

**Figure 3.** What happens as the fixed floor is set deeper. (a) How well the model fits: best with the floor at about 2 m, and worse the deeper it goes. (b) The drainage the model works out. Blue shading shows the range of levels read on the open dune, and the green line is the fitted-level model.

![](Pictures/NRG_plain_v1_33_50_56_split_model_b_open43.png){width="460.00pt" height="197.28pt"}

**Figure 4.** The 2018 test at the 43 open-dune wells. Left and centre: how far each model is from the readings month by month, running forward and running back; zero is a perfect forecast. Right: each well's skill, forward against back. Green is the fitted-level model, grey the fixed floors, orange the TLM.

## []{#anchor}Two years of readings are enough

Fitted to only 24 months, the fitted-level model still has a skill of 0.86, against 0.87 from the whole record before 2018. The floor at 3.0 m drops to 0.77. So the fitted level's advantage is clearest where a record is short.

The model's drainage number takes longer to settle, about 48 months at a typical well. A short record gives a usable forecast before it gives a number worth quoting.

## []{#anchor}The older readings

A **hindcast** runs a model over past years on today's settings. It asks whether today's dune, given the weather of the time, would have had the water levels that were written down.

*The dry years, 1989--96.* At the 5 wells on open ground the fitted-level model puts the water 0.18 m too high, with a skill of 0.30. Here the floor at 3.0 m does better: 0.05 m too low, with a skill of 0.70 (Figure 5). With only five wells, and a result that changes with the rain gauge used, this period does not settle which model is better. It does show the fitted-level model's main weakness, which Section 6 returns to.

![](Pictures/NRG_plain_v1_33_39_04_hindcast_open_ground.png){width="440.00pt" height="354.19pt"}

**Figure 5.** The dry years, 1989--96, at the 5 wells on open ground. Black: the readings. Green: the fitted-level model, which mostly runs a little too high. Grey: the fixed floors. The last panel gives each well's average error; above zero is too wet.

*The wet years, 2005--09.* At 16 wells the two models do equally well and err the other way, by about the same amount: 0.13 m too low with the fitted level and 0.12 m with the floor at 3.0 m.

*Ranwell's readings, 1951--53.* We know which slack each of Ranwell's pipes stood in, but not where in it, so only the yearly rise and fall can be tested. The fitted-level model follows it best, with a skill of 0.82 against 0.46 for the floor at 3.0 m (Figure 6).

![](Pictures/NRG_plain_v1_33_44_07c_hindcast_paper_open43.png){width="420.00pt" height="389.55pt"}

**Figure 6.** Ranwell's seasons, 1951--53, at three places on the warren. Black: Ranwell's readings. Green: the fitted-level model at the nearest modern well. Grey: the fixed floors. Each line has been moved up or down to the same average, so this shows the seasons and not the level.

## []{#anchor}Help from a neighbouring well

Water levels in neighbouring wells rise and fall together. So a gap in a record is best filled from the nearest well that was being read, not from a model: hidden spring levels were put back to within 0.041 m, against 0.122 m for the fitted-level model.

A new well can also start on its neighbour's model. One thing has to be put right first. The neighbour's fitted level is a depth below the ground at the neighbour, so it is moved by the difference between the two wells' depths to water, read in the same month. With that done, the skill is 0.81, against 0.86 on the well's own settings. Once a well has two years of its own readings, it should use its own.

## []{#anchor}Where the fitted level lies

The water table under the open dune is a dome. It rises from the lake to a crest about 860 m into the warren, then falls to the shore (Figure 7). The fitted level follows the dome from well to well, below the average water level at every well. It is above the level of the sea at high water, and far above it inland. At the middle well it lies 1.3 m below the ground, close to the lowest level ever read there. No single base could be near it everywhere.

The record places it only loosely, because a slightly deeper level with slightly slower drainage fits almost as well.

![](Pictures/NRG_plain_v1_33_dome_balance.png){width="350.29pt" height="470.00pt"}

**Figure 7.** The water-table dome. (a) The average water table seen from above, with arrows showing which way the water moves and the crest in red. (b) A slice from the lake over the crest to the shore: circles are the wells' average levels and triangles their fitted levels.

## []{#anchor}Looking ahead to the 2050s and 2080s

Under the Met Office's high-emissions climate scenario, the fitted-level model puts the typical lasting fall of summer levels on the open dune at 0.17 m in the 2050s and 0.35 m in the 2080s. Uncertainty in the climate alone spreads the 2080s figure from 0.12 to 0.59 m.

These falls assume that the fitted level stays where it is. The readings hint that it does not: it seems to sink in dry years. If it also sinks in a drier climate, the fall by the 2080s could be 0.64 to 0.83 m. That is not a tested forecast, but it shows that 0.35 m is more likely to be too small than too large.

## []{#anchor}A forecast of 2026

The analysis ends in February 2026. The models were run on from there, and their forecasts written down, before the later readings were opened. March to November 2026 was dry, with 533 mm of rain against the usual 718 mm. The fitted-level model missed by 0.11 m at the typical well. Quoting each month's usual level would have missed by 0.26 m (Figure 8). The fixed floors did equally well, so the year shows that the forecasts work but does not choose between the models.

Two models that learn from the data, with no idea of drainage built in, were tried as well. They forecast about as well in today's climate. But when one of them was tested on a climate like the 2080s, where the right answer was known, it got the answer badly wrong. The record holds no warming on that scale for it to learn from.

![](Pictures/NRG_plain_v1_33_48u_05_forecast_2026.png){width="460.00pt" height="186.88pt"}

**Figure 8.** (a) The forecast of 2026 at 39 open-dune wells: readings in black, the fitted-level model in blue, one of the learnt models in orange and the usual level for each month dashed. (b) The learnt model tested on the 2080s. Blue is the known answer, split into the part due to rain and the part due to evaporation; orange is what the learnt model gave back. It gets the evaporation badly wrong.

**Table 1.** The main tests on the open dune. Skill: 1 is perfect, 0 is no better than the average level, and below 0 is worse. Level error: + is too wet, − too dry. All figures are for the typical (median) well. ---: not tested.

  ------------------------------------------ ------- ------- -------
  Skill on the months it was fitted to       0.90    0.87    0.40
  Skill, fitted before 2018 and run after    0.87    0.85    −0.33
  Skill, fitted after 2018 and run back      0.82    0.80    −0.83
  Skill from only two years of readings      0.86    0.77    −1.1
  Skill on Ranwell's seasons, 1951--53       0.82    0.46    ---
  Skill, the dry years 1989--96              0.30    0.70    −16
  Level error, 1989--96 (m)                  +0.18   −0.05   −1.03
  Level error, the wet years 2005--09 (m)    −0.13   −0.12   ---
  Typical miss, March to November 2026 (m)   0.11    0.10    0.14
  ------------------------------------------ ------- ------- -------

# []{#anchor}5. The forest

No model here knows about trees. Applying them to the forest wells asks how far a model made for open dune will carry.

In the coastal forest it carries well: the fitted-level model's skill is 0.85 forward and 0.82 back, about the same as on the open dune.

Under the main forest it is 0.72 and 0.50 at the typical well, and two of the ten wells defeat every model. The water table there returns so slowly that the record cannot say what level it drains towards, except at one well. Most of these wells can still be forecast in today's climate, and the floor at 3.0 m does so about equally well. But they cannot be taken into a different climate, because nothing in the record says where they would settle.

There is also something the models miss. For the same weather, the main-forest wells stood higher after 2018 than before. It is not the felling of December 2017, because wells far from the felled block shifted as much, and no drains were changed. Either the ground there stores water over several years, longer than these models can remember, or the tree canopy has opened up. The record cannot say which.

# []{#anchor}6. Discussion

**Which model to use.** On open dune, the fitted-level model. A fixed floor set just below the deepest reading comes close to it when the record is long, but the fitted level does better on a short record, and nobody has to choose it.

**Why it works.** A dune well is fed from higher ground as well as drained to lower ground. Telling the model that the water drains to a deep base slows its response, harms the forecast from a short record and makes the projected fall larger.

**Its main limit.** In the dry years 1989--96 it put the water 0.18 m too high, further out than over any modern stretch of the same length. That is what an error that grows in a drier climate would look like. The felling, the retreat of the coast and a different way of working out evaporation were checked, and none is shown to explain it.

**Weather can look like trees.** Run on the weather alone, with no trees in it, the model lowers the open dune by 0.43 m between the wettest years around 1960 and the dry years of the mid-1970s. The forest was growing up over the same years. So a fall at that time is not, by itself, evidence that the trees drew the water down.

**How to use it.** Figure 9 sets out what the model can be used for.

-   For the coming years, two years of a well's own readings are enough.
-   A new well can start on its neighbour's settings, corrected by one shared reading, until it has two years of its own.
-   For a lasting drier climate, allow about 0.2 m for the model's own error, and plan for the possibility that the fall is larger than the main figure.
-   Where the record does not show what level a well drains towards, as at most main-forest wells, do not project it into another climate.

![](Pictures/NRG_plain_v1_33_48r_05_decision_tree.png){width="440.00pt" height="365.09pt"}

**Figure 9.** What the model lets you predict. Start from the record a well has and follow the path down. Green: usable. Amber: usable if about 0.2 m is allowed for error. Red: no projection should be made. In the chart, NSE is the forecast skill, and coefficients are the model's settings.

**Trying this elsewhere.** The same tests can be run wherever there is a monthly record and a weather station. Split the record and forecast both ways. Shorten it, to see how little will do. Run the model back over any old readings. And try a neighbour's settings. The numbers will differ from site to site; the procedure should not.

# []{#anchor}7. Conclusions

A water-table model should be chosen by how well it forecasts months it has not seen, not by how well it fits. At Newborough, models in which a high water table drains faster than a low one could forecast the open dune, and the others could not. The best lets the record set the level the water drains towards. That level is not the bottom of the aquifer. It is where the groundwater arriving at a well matches the groundwater leaving.

With two years of monthly readings, that model forecasts the coming years well. Under the main pine forest it cannot be taken into another climate, and in a drier climate it is likely to put the water too high. By the 2080s, summer levels on the open dune could fall by 0.35 m if the fitted level holds still, and by 0.64 to 0.83 m if it sinks.

# []{#anchor}Glossary

**Dipwell.** A shallow perforated pipe in which the water level is measured by hand.

**Fitted level.** The level a well drains towards, worked out by the model from the well's own record. It is where groundwater arriving matches groundwater leaving, and not the bottom of the aquifer.

**Fitted-level model.** The model the paper recommends for open dune: drainage that gets faster the higher the water stands above the fitted level.

**Fixed-floor model.** The same model with the level chosen beforehand: 3.0 m below the ground, or the level of the sea at high water.

**Forecast skill.** A score of how well a model's run matches the readings: 1 is perfect, 0 is no better than the average level, and below 0 is worse. The paper calls it the Nash--Sutcliffe efficiency (NSE).

**Free run.** Running the model on the weather alone, never correcting it with the readings.

**Hindcast.** Running the model back over past years, to compare it with old readings.

**Traditional linear model (TLM).** Rain in, evaporation out, and the same drainage every month whatever the level. Nothing pulls the level back.

**Water budget.** Rain in and evaporation out, with no drainage at all.

# []{#anchor}Further reading

Hollingham, M. (2026) Forecasting a dune water table from monthly dipwell records: why the drainage level should be fitted. In preparation.

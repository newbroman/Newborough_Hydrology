<!-- GENERATED MIRROR of docs/papers/paper_M/PaperM_plain_v1_21.odt — do not edit. source-sha256=355f8e5f9547b24d pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

Forecasting a dune water table: a plain-language guide to the methods paper

M. Hollingham

December 2026

This guide explains, without equations, a scientific paper about which simple groundwater model to use for forecasting from monthly water levels: *Forecasting a dune water table from monthly dipwell records: why the drainage floor should be fitted* (Hollingham, 2026). It follows the paper section by section, with the same section numbers. Every number in it is taken from the same project files as the paper, so the two always agree. Words in bold on first use are explained in the glossary at the end.

# []{#anchor}1. Introduction

Dune slacks, the damp hollows between sand dunes, are among the richest wildlife habitats on the coast, and they depend on groundwater. How wet a slack is in spring and how far the water falls in summer decide which plants and animals can live there.

At most sites the only record of that groundwater is a set of shallow pipes, called **dipwells**, in which someone measures the water level by hand about once a month. Newborough Warren on Anglesey has 88 of them across 865 hectares of dunes and pine forest, and some have been read for over twenty years.

What managers most want from that record is a forecast: how the water table will respond to the coming years, and to a changing climate. The rain that soaks in, the water that drains away underground and the water drawn back up by plants and the sun are rarely measured at such sites, so the forecast comes from a simple model fitted to the water levels themselves.

Three such models are in common use, and they differ in one thing: how the water table drains between rain events. The simplest has no drainage at all. Another drains towards a floor chosen in advance. The third drains towards a floor it works out for itself from the record. Models like these are usually chosen by how well they fit the record. This paper chooses between them by how well they forecast months they have not seen: recent years held back from the fit, and old records from a past climate. Section 3 sets out the three models and the tests, Section 4 scores every model on every test, and Section 5 says which to use, where it falls short, and how to use it.

# []{#anchor}2. Site, record and fitting bases

Newborough Warren is a coastal dune system of 865 hectares. The 88 dipwells are read at the end of each month. Monthly rainfall and evaporating power come from one weather station, RAF Valley, 16 km away.

The study uses a reference network of 66 wells: those with at least 100 months of record that are still being read at the end of it. Their records are longer than that minimum, with a median of 192 months (from 140 to 252).

The wells have been grouped by the shape of their records in a companion paper; this one uses none of those groups. Results are given for each well, or for open dune and pine forest, or for two named sets of forest wells: the main forest and the coastal forest.

The numbers a study reports belong to the stretch of record they were fitted on, so the paper says which applies to every result. Every fit is of a well on its own, on its full record or on a common window, the same 98 months at every well, ending in February 2026, so that wells are compared under the same weather. A month when a well was dry still counts, as a level too low for the pipe to read.

# []{#anchor}3. Three models and how they are tested

Think of the ground as a bath with no plug, standing in a pool of water. Each month:

-   **rain** tops the bath up;
-   **evaporation and plant use** draw water back out from the top;
-   **drainage** passes water through the plug hole: out into the pool when the water in the bath stands higher than the pool, and in from the pool when it stands lower, faster the bigger the difference.

The three models are three versions of this bath. Each works one month at a time and predicts how far the water level will move. Each has numbers worked out from the record at each well: how much the water rises for each millimetre of rain, and how much it falls for each millimetre of evaporating power in the air. The models differ in the drainage.

## []{#anchor}3.1 The traditional linear model (TLM)

The **traditional linear model** has rain in, evaporation out and a constant term, which works like a leak that drains the same amount every month whatever the water level: there is no pool, and nothing about the leak depends on how full the bath is. Because that leak does not grow when the water stands higher, nothing pulls the water table back towards a usual level when the model is run forward on its own, so each month's error is carried into every month after it.

## []{#anchor}3.2 The fitted-floor model: drainage to a fitted floor

**Pastas** is widely used free software for fitting a well's record against rainfall and evaporation. Written one month at a time, its model is the bath with no plug standing in the pool, where the model works out the level of the pool for itself from the record. When the water in the bath stands above the pool it drains out; when it stands below, water drains in; and the bigger the difference in height, the faster it flows. This is the **fitted-floor model**. Its **drainage coefficient** says what fraction of any departure from the water table's usual level is made up each month. Fitted to the same wells, Pastas and the fitted-floor model agree well by well, with rank correlations of 1.00, 0.97 and 0.98 for the rain, evaporation and drainage coefficients on 63 wells. That shows the code does what it should; it is not evidence that the model is right.

![](Pictures/NRG_plain_v1_20_48_01_pastas_vs_ssm.png){width="300.00pt" height="540.00pt"}

**Figure 1.** Pastas against the fitted-floor model, well by well, for the rain, evaporation and drainage numbers, each fitted to the whole record. Points on the dashed line agree exactly. Crosses mark wells where Pastas cannot pin down how quickly the water table returns.

## []{#anchor}3.3 The fixed-floor model: drainage to a fixed floor

The obvious physical alternative is to choose the floor first, so that drainage runs to a real level. This is the **fixed-floor model**. In the bath picture, the pool is held at the level of the plug hole, and that depth is set before the model sees the record instead of being worked out from it; the model works out only how fast water passes through, and as in the fitted-floor model the flow is faster the bigger the difference in height. Two floors are tested: 3.7 metres below ground at every well, set deliberately below the range the water table moves through, so that water only ever drains out; and each well's depth to the sea at mean high water, the one real outlet that can be named, which lies between 1.7 and 12.5 metres below ground.

## []{#anchor}3.4 How the models are tested

Every test is scored for all three models, fitted to the same months at the same wells. Every test is a **free run**: the numbers are fitted to a stretch of record, and the model is then run forward on the weather alone, working out each month from its own previous month and never from the readings. It is scored with the **forecast skill**, where 1 is perfect, 0 is no better than the well's average level and below 0 is worse.

Three tests take the models outside the months they were fitted on: the modern record split at January 2018, fitted on one side and run across the other, both ways; the Countryside Council for Wales readings of 1989--96 at 9 wells, in a decade drier than anything in the modern record; and Derek Ranwell's readings of 1951--53 at three places on the Warren, whose positions are uncertain, so that only the seasonal rise and fall is scored.

# []{#anchor}4. Results

## []{#anchor}4.1 In-sample: what the drainage term adds

At each well the three models were fitted on the common window and run freely over the same months. The traditional linear model scores 0.38 at the median well, and at 6 wells it does worse than simply guessing the average. With a leak that grows with the water level the median rises: to 0.83 with the fitted floor, and to 0.76 and 0.70 with a floor fixed at 3.7 metres or at the sea. A model whose leak does not respond to the water level cannot forecast.

## []{#anchor}4.2 Across the 2018 split

Fitted on the years before January 2018 and run freely over the years after, the fitted-floor model's median skill is 0.77; run the other way round, 0.79. The fixed-floor model scores 0.60 and 0.69 with its floor at 3.7 metres, and 0.45 and 0.51 with its floor at the sea. The fitted-floor model is the better of the two at 94 % of wells going forward and 79 % going back. Each of these runs starts from the first reading of the years it is tested on. Started instead in 1930 and left to find its own level, as the old-record tests are, no model's median changes by more than 0.03, and the fitted-floor model still wins at 92 % and 83 % of wells. The traditional linear model fails: −0.69 forward and −0.20 back, below zero at 41 of the 66 wells.

![](Pictures/NRG_plain_v1_20_48_07_split_free_run.png){width="468.00pt" height="389.29pt"}

**Figure 2.** The 2018 test at two wells, one on the open dune (WMC1) and one under the main forest (CEH34). Each model learns its numbers from the readings before January 2018 (grey) and is then run on the weather alone. On the open dune the fitted-floor model (blue dashes) follows the readings closely, while the traditional linear model (orange dots) drifts too low in dry summers. Under the main forest every model misses the wet winters of 2021 and 2024.

Every model fails under the main forest, where the fitted-floor model scores 0.12 forward and 0.20 back. One thing happened at the split itself. In December 2017, a block of trees beside the main forest was clear-felled. That is only one month before the split, and in winter, when trees draw little water. Removing trees changes how much water is drawn out of the ground, so at the well in the felled block and the wells next to it, a model fitted on the years before the felling is forecasting ground that has since changed. That could make the forward forecast fail there. But it touches only a handful of wells, not the forest as a whole, and the forest fails just as badly the other way round, when the model is fitted on the years after the felling and run back over the years before it. The miss is a shift in level, and it is the same across the forest. Run back over 2010--2017 on numbers learned after 2018, the fitted-floor model puts the main-forest wells a typical 0.27 metres too high, and run forward 0.28 metres too low, against less than 0.1 metres on the open dune and in the coastal forest. The shift is the same at the two wells beside the felled block (0.27 metres) as at the five forest wells away from it (0.24 metres), and it grew through the years before 2018, from 0.12 metres in 2010 to 0.67 metres in 2017. The felling is not why the forest fails.

![](Pictures/NRG_plain_v1_20_50_56_split_model_b.png){width="468.00pt" height="378.58pt"}

**Figure 3.** The 2018 test both ways, at the typical well of each group: the open dune, the coastal forest and the main forest. Left: the models learn from the years before 2018 and run forward. Right: they learn from the years after and run back. Black is the readings; green the fitted-floor model; grey the fixed-floor model, with its floor at 3.7 metres (dashed) and at the sea (dash-dot). Levels are measured from the ground surface (dotted). Under the main forest the models run too low going forward and too high going back.

## []{#anchor-1}4.3 How much record each model needs

For a forecast, less than you might expect. Fitted on only 24 months before 2018, the fitted-floor model's median skill is already 0.71, against 0.76 with all of them. On the same 24 months the fixed-floor model falls to −0.12, and the traditional linear model to −6.1.

The drainage coefficient itself takes longer to settle. The fitted-floor model's settles, to within 20 % of its full-record value, after 60 months at a typical well. The fixed-floor model's settles after 36, because a floor set in advance cannot trade off against the model's own resting level. Under the main forest the fitted-floor model's drainage coefficient settles at only 7 wells, and only after 144 months. So a short record gives the fitted-floor model a forecast before it gives a settled drainage coefficient; the fixed-floor model is the other way round.

## []{#anchor-1}4.4 The two hindcasts

A **hindcast** runs a model over past years, using today's numbers. The paper uses two kinds, and they do different jobs: the well-by-well hindcasts test the models; the hindcast of the whole warren uses the fitted-floor model.

In the well-by-well hindcasts each well is run from 1930 on the RAF Valley weather with its own present-day numbers, and its levels are compared with the old readings, which no fit has seen. The early start just lets the model forget where it began. The question is whether today's ground, given that era's weather, reproduces the levels then recorded.

The warren hindcast shows how wet the open dune as a whole would have been under the weather of every month since 1930. One rule for the open dune is run from 1930, matched to the measured median of the wells over the years they were read, and turned into areas of open water and wet slack floor with two curves fitted to 43 Sentinel-2 satellite images. Because it is matched to the well record, it is a picture of the past, not evidence that the model is right.

![](Pictures/NRG_plain_v1_20_47_06b_free_run_vs_wells_paper.png){width="468.00pt" height="209.37pt"}

**Figure 4.** The open-dune rule, run on the weather alone from 1930 (green), against the typical level of the measured wells in months when at least 20 were read (black), over the years they were read. The rule learned its numbers from these wells, so this shows how well it fits, not a test it could fail.

![](Pictures/NRG_plain_v1_20_47_04_hindcast_still_2000-12.png){width="468.00pt" height="263.25pt"}

**Figure 5.** One month of the warren hindcast, December 2000. Blue is open water and yellow is wet slack floor, worked out from the model's water level; pale orange is slack floor wetter than anything measured. The strip below gives the modelled water level for every month since 1930. It pictures today's warren under that month's weather; it is not a record of what happened.

For the dry decade of 1989--96 the models are compared first at the 5 wells on open ground, all at least 275 metres from the forest. There the fitted-floor model puts the water table 0.12 metres too high at the median well, with a skill of 0.44. The fixed-floor model is too low: 0.30 metres with its floor at 3.7 metres (a skill of −0.17), and 0.37 metres with its floor at the sea (−0.66). The traditional linear model, which cannot be run from 1930, is 1.47 metres too low when started from the first reading. The wells under the trees are reported separately, because none of the three models knows about a canopy, and under the trees all three fail. One open well, NW13, only 57 metres from the forest edge, behaves like the forest wells: the fitted-floor model scores −1.51 there and is 0.44 metres too high. Across the six open wells, the further a well is from the forest, the better the fit. Taken over all 9 wells together, the fixed-floor model with its floor at 3.7 metres looks closest, only 0.02 metres out, but that is wells too dry on open ground balanced by wells too wet under the trees. At NW11, WMC3 and NW13 the water fell below the bottom of the pipe; the true level was lower still, and every model sits above those readings.

![](Pictures/NRG_plain_v1_20_39_04_hindcast.png){width="420.78pt" height="491.07pt"}

**Figure 6.** The dry decade, 1989--96, at the 9 wells read then, grouped by what covers the ground: open ground; NW13, open ground beside the forest edge; forest then and now; and NW9, open then and under trees now. Black dots are the readings; the blue line is the fitted-floor model, run from 1930 with today's numbers, and the blue band shows how far it moves with the uncertainty in its rain number; the grey lines are the fixed-floor model with its floor at 3.7 metres (dashed) and at the sea (dash-dot). The dotted line is the bottom of the pipe: at the wells marked \"goes dry\", readings resting on it mean the water had fallen below the pipe. On open ground away from the forest the blue line follows the readings closely; beside and under the trees every model is too wet.

For Ranwell's seasons the fitted-floor model does well, with a median skill of 0.83 at the three main sites, against 0.46 for the fixed-floor model with its floor at 3.7 metres. The two results do not conflict: the seasons test scores the swing about the average, and the dry decade scores the average itself.

![](Pictures/NRG_plain_v1_20_44_07c_hindcast_paper.png){width="468.00pt" height="407.68pt"}

**Figure 7.** Ranwell's seasons, 1951--53, at three sites. Black: the monthly average of Ranwell's readings. Green: the fitted-floor model at the nearby modern well, run from 1930, with its average difference from the readings removed. The model follows the seasonal rise and fall.

## []{#anchor-1}4.5 Neighbouring wells

Where a well's own record has a gap, it is better filled from a measured neighbour than from any model. With stretches of 54 months hidden in turn, each well's average spring level was put back from its nearest measured neighbour with a typical miss of 0.041 metres, against 0.091 metres from the fitted-floor model run on the weather.

![](Pictures/NRG_plain_v1_20_51_10_gap_fill_nearest.png){width="468.00pt" height="224.64pt"}

**Figure 8.** Filling a gap from a neighbour. (a) How far each method missed the hidden spring level, in a stretch before 2018 (red: March 2006 to August 2010) and one after it (blue: September 2021 to February 2026), with neighbours closer than 50 metres left out; bars are medians on a log scale, and the model bar is the fitted-floor model run on the weather. (b) The same misses against the distance to the neighbour; the dashed line is the 50-metre cut-off.

Can a new well borrow a neighbour's numbers? Each well's fitted-floor numbers, fitted on the years before 2018, were run at its nearest neighbour (typically 123 metres away) and scored month by month on the neighbour's readings since 2018, against limits set before the test. On the open dune both hold: r² 0.82 against 0.83 with the well's own numbers, and a typical miss of 0.10 metres against 0.07. In the forest the rises and falls carry over (r² 0.68 against 0.70) and the level holds, narrowly.

## []{#anchor-1}4.6 Where the fixed floor does better

The fixed-floor model wins on two things. Its drainage coefficient settles on a shorter record, 36 months against 60. And it can be worked out under the main forest, where the fitted-floor model's cannot. Both come from fixing the floor, which nothing measured fixes.

It did not deliver the physics it was built for. At one main-forest well, CEH14, the 3.7-metre floor still gave drainage running the wrong way, and its forecast fell apart (a skill of −3.53, against 0.28 for the fitted-floor model). And its closer average on the dry decade does not survive separating the open ground from the forest.

**Table 1.** The three models on the main tests. Each figure is the median over the wells. Skill: 1 is perfect, 0 is no better than the well's average level, and below 0 is worse. The level error is the model's level less the reading, so + is too wet. ---: not tested.

  ---------------------------------------------------- ------- ------- -------
  Skill, run freely over the months it was fitted to   0.83    0.76    0.38
  Skill, fitted before 2018 and run after              0.77    0.60    −0.69
  Skill, fitted from 2018 and run back                 0.79    0.69    −0.20
  Skill, fitted on only 24 months before 2018          0.71    −0.12   −6.1
  Skill on Ranwell's 1951--53 seasons                  0.83    0.46    ---
  Skill, 1989--96, the 5 open-ground wells             0.44    −0.17   −35
  Level error (m), 1989--96, the same 5 wells          +0.12   −0.30   −1.47
  ---------------------------------------------------- ------- ------- -------

# []{#anchor-1}5. Discussion

## []{#anchor-1}5.1 Which model to use, and why

The fitted-floor model is the one to use. It forecasts best on every test within the recorded climate: on the months it was fitted to, across the 2018 split both ways, and from two years of record. It reproduces the seasons of another climate. On the dry decade it is closest on open ground. The traditional linear model drifts on every free run, so a forecast needs a leak that responds to the water level. The fixed-floor model's advantages are narrower than they look, and its one remaining use is as the other candidate's answer in a drier climate.

## []{#anchor-1}5.2 Limits of the fitted-floor model

For the dry decade of 1989--96 it puts the water table on open ground 0.12 metres too high. That is within the model's ordinary error over a stretch that long. Run the same way at the same wells over every 84-month stretch of the modern record before the years it was fitted on, it is between 0.22 metres too low and 0.06 metres too high. 1989--96 was 110 millimetres a year drier than the modern average, and the model runs higher there than over any modern stretch; but the two driest modern stretches put it 0.22 metres too low and 0.01 metres out. One dry decade cannot show whether a drier climate pulls the model too high. If it does, the reason would be that the model returns quickly to a resting level learned from the modern record, so a lasting drier shift would pull its level down less than the real one fell. Part of any miss may also be the warren's own change since: the forest has grown and been felled, and the coast has retreated. Three other explanations were checked and ruled out: the model's numbers held from then to now away from the felled ground; a different way of calculating evaporation would make the model wetter still, not drier; and the coast's retreat since then has left no mark, because the model's miss shows no trend with distance from the sea across the 9 wells, which lie 0.4 to 1.5 kilometres from it.

Under the main forest its drainage coefficient cannot be worked out from the record, so the forest is not projected and is reported as a range. The coastal forest, which is also pine, behaves normally, which points to the main forest's ground rather than its trees.

Its resting level is fitted, not physical. The model's constant and its drainage coefficient are almost interchangeable: their estimates correlate at 0.96 at the median well. The level its drainage refers to lies about 1.6 metres below ground at the median well. It describes the water level, not the bottom of the aquifer.

## []{#anchor-1}5.3 Using the chosen model

For the coming years, a well's own numbers or a neighbour's will do, from its whole record or from two years of it. For another climate's seasons, a well's own numbers will do. For a lasting drier spell, on open ground, a well's own numbers put the 1989--96 water table 0.12 metres too high from its whole record, and between 0.08 metres too low and 0.21 metres too high from shorter records; all 15 are within the model's ordinary error over a stretch that long. A shorter record adds little.

![](Pictures/NRG_plain_v1_20_50_55_decision_tree_wells.png){width="468.00pt" height="424.13pt"}

**Figure 9.** What the model lets you predict. Each path starts from a well's record and ends in the fitted-floor model's skill on the coming years (after 2018), on another climate's seasons (Ranwell's 1951--53 readings) and over a lasting drier spell (the 1989--96 levels, on open ground). Ticks and crosses show whether a neighbour's numbers pass the test against the well's own, on a rule set before the test, and, on the drier spell, whether a well's own numbers fall within the model's ordinary error over a stretch that long (0.22 metres). The main forest is not predicted.

Under the Met Office's high-emissions climate scenario (UKCP18), the fitted-floor model puts the typical lasting fall of the summer water level at 0.20 metres in the 2050s, a climate about as much drier as the 1989--96 decade, so within what the hindcast has tested. In the 2080s it is 0.37 metres, under a climate drier than anything in the record. The record cannot say whether these falls are too small: the one dry decade puts the model too high, but by no more than its ordinary error. The fixed-floor model, the other candidate, puts them at 0.27 and 0.48 metres, because its slower return carries a summer deficit forward. That is quoted beside every projection as the other candidate's answer, not as a second forecast. The main forest is not projected.

Models like Pastas's are the right kind for forecasting within the recorded climate, and the tests here support that use. What is less usual is to test a forecast against a different climate. At Newborough that test finds the model's main weakness, and it needed records older than the present wells.

**Table 2.** Each model's numbers at Newborough: the median over each set of wells, except under the main forest, where it is the range over the wells, since its drainage coefficient cannot be worked out from the record. Rain is how many millimetres the water table rises for each millimetre of rain; evaporation, how many it falls for each millimetre of evaporating power in the air; the drainage coefficient, the fraction of a departure made up each month (for the fixed floor, a departure from its fixed floor); the constant leak, how far the traditional linear model lowers the level every month whatever the level. The three models' numbers differ because each model asks them to do a different job: without drainage the traditional linear model's leak and rain must balance on their own.

  ------------------------------------------------------ ------- ------- ----------------- -------
  Fitted floor: rain                                     3.59    2.03    1.66 to 3.58      3.36
  Fitted floor: evaporation                              2.36    1.38    2.10 to 4.21      2.30
  Fitted floor: drainage coefficient (a month)           0.155   0.100   ---               0.136
  Fixed floor, 3.7 m: rain                               4.26    2.21    2.10 to 3.45      3.92
  Fixed floor, 3.7 m: evaporation                        1.51    1.15    2.08 to 3.88      1.57
  Fixed floor, 3.7 m: drainage coefficient (a month)     0.071   0.045   −0.024 to 0.039   0.065
  Traditional linear model: rain                         4.42    2.27    1.83 to 3.76      3.90
  Traditional linear model: evaporation                  1.08    1.03    1.96 to 4.18      1.23
  Traditional linear model: constant leak (mm a month)   250     122     −107 to 146       229
  ------------------------------------------------------ ------- ------- ----------------- -------

## []{#anchor-1}5.4 Open questions

Two questions remain open. Where is the bottom of the aquifer that the water drains to? A mapped clay surface or an outlet level would fix the fixed-floor model's floor from outside the fit, and would bring it back as a physical model. And what matters for the plants: the level each month, or how long the water stays above some depth, or when the spring peak comes? The model should be scored on whatever that is.

# []{#anchor-1}6. Conclusions

Of three simple models fitted to a monthly water-level record, the standard Pastas model written one month at a time, with a floor it works out for itself, is the one to use for forecasting. Within the recorded climate it forecasts from two years of readings, and a new well can borrow a neighbour's numbers. A model whose leak does not change with the water level drifts and cannot forecast. A floor fixed in advance forecasts worse on every test within the record, and its closer average on a drier decade comes from misses that cancel.

Its untested ground is a lastingly drier climate: for the one dry decade on record it puts the water table on open ground 0.12 metres too high, within its ordinary error. At Newborough, under a high-emissions climate, it puts the typical fall of the summer water level at 0.20 metres in the 2050s and 0.37 metres in the 2080s. The record cannot say whether those falls are too small, so the fixed-floor model's 0.48 metres for the 2080s is quoted beside them, to show how much larger the fall could be under the other model; it is not a second forecast. The main forest is left out, because its drainage coefficient cannot be worked out from the record.

# []{#anchor-1}Glossary

**Dipwell.** A shallow perforated pipe in which the water level is measured by hand.

**Drainage coefficient.** The model number that says what fraction of a departure from the water table's usual level is made up each month.

**Fitted-floor model.** Pastas's model written one month at a time: a bath with no plug standing in a pool whose level the model works out for itself from the record; water drains out when the bath is above the pool and in when it is below. The model the paper recommends.

**Fixed-floor model.** The same model with the pool's level set in advance, at the level of the plug hole: 3.7 metres below ground, or the well's depth to the sea at mean high water.

**Forecast skill (efficiency).** A score of how well a model's run matches the readings: 1 is perfect, 0 is no better than the average level, and below 0 is worse.

**Free run.** Running the model forward on the weather alone, never correcting it with the readings.

**Hindcast.** Running the model back over past years, to compare it with old readings or to picture the past.

**Pastas.** Widely used free software for fitting a well's record against rainfall and evaporation.

**Traditional linear model.** Rain in, evaporation out and a constant leak, the same every month whatever the level; nothing pulls the level back.

# []{#anchor-1}Further reading

Hollingham, M. (2026) Forecasting a dune water table from monthly dipwell records: why the drainage floor should be fitted. In preparation.

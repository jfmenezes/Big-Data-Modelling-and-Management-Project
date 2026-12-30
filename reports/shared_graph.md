# BDMM — Final shared graph evidence

Core build: f6410d43d1a4d8d5c5222a4f49de9762fc743d1906515878412ebfecd7d4ba4d
Enrichment build: 4112e5108511bf7eca1098dc02f0974aa091df744cbd48731335b4d01f9089d3

## Validation scope
Stage 07 performed exact payload and full original/core digest checks. Stage 08 rechecked live markers, counts, endpoint labels, DOB coverage, valuation ownership, schema, all 7 contracts and full Q1/Q5 groups, Q4 pair IDs and Q6 event IDs. 60 stratified valuation event checks matched the stage 07 export. Not a fresh full-graph digest. No database writes.

## Original vs final (same experiment, all workloads)
```
                                     workload baseline candidate  baseline_median_ms  candidate_median_ms  speedup_x  median_paired_speedup_x  faster_rounds  time_reduction_pct  baseline_db_hits  candidate_db_hits  db_hit_reduction_pct
                 Q1_candidate_club_flow_top20 original     final            3202.988              957.047      3.347                    3.480              7              70.120           4101787             946365                76.928
                  Q2_player_history_by_raw_id original     final               2.408                2.359      1.021                    1.001              4               2.035                39                 29                25.641
                       Q3_season_fee_presence original     final             211.673               77.674      2.725                    3.171              7              63.305            680360              98823                85.475
Q4_raw_player_adjacent_unique_timestamp_pairs original     final            2073.593              341.135      6.079                    6.894              7              83.549           1652953            2249624               -36.097
         Q5_continuous_three_move_paths_top20 original     final            6748.054             2346.949      2.875                    2.567              7              65.220           6625735            5230935                21.051
         Q6_standard_gbp_fee_totals_by_season original     final             522.476               37.836     13.809                   14.147              7              92.758            666814              23925                96.412
           Q7_continuous_gbp_buy_sell_by_club original     final            7449.496             1247.260      5.973                    5.413              7              83.257           6941209            2685637                61.309
```

## Valuation lookup index experiment
Four fixed single-player/date cases, not a representative population benchmark. Forced scan/index comparisons are interpretable only if access checks passed. Automatic planning and traversal are also reported.
```
 workload  baseline candidate  baseline_median_ms  candidate_median_ms  speedup_x  median_paired_speedup_x  faster_rounds  time_reduction_pct  baseline_db_hits  candidate_db_hits  db_hit_reduction_pct
V_1222558      scan     index             171.618                2.743     62.561                   67.091              7              98.402            342630                  5                99.999
V_1222558      scan      auto             171.618                2.424     70.794                   65.637              7              98.587            342630                  5                99.999
V_1222558 traversal      auto               2.772                2.424      1.143                    1.143              5              12.534                23                  5                78.261
V_1222558 traversal     index               2.772                2.743      1.010                    1.099              4               1.025                23                  5                78.261
V_1587635      scan     index             155.631                2.665     58.407                   61.980              7              98.288            342633                  6                99.998
V_1587635      scan      auto             155.631                2.666     58.387                   60.966              7              98.287            342633                  6                99.998
V_1587635 traversal      auto               2.194                2.666      0.823                    0.869              3             -21.463                33                  6                81.818
V_1587635 traversal     index               2.194                2.665      0.824                    0.802              3             -21.422                33                  6                81.818
V_1795887      scan     index             164.516                2.876     57.195                   57.195              7              98.252            342630                  6                99.998
V_1795887      scan      auto             164.516                2.925     56.253                   71.496              7              98.222            342630                  6                99.998
V_1795887 traversal      auto               2.499                2.925      0.855                    1.062              5             -17.012                28                  6                78.571
V_1795887 traversal     index               2.499                2.876      0.869                    0.869              3             -15.084                28                  6                78.571
 V_761586      scan     index             136.230                2.398     56.800                   61.561              7              98.239            342623                  3                99.999
 V_761586      scan      auto             136.230                2.713     50.219                   61.624              7              98.009            342623                  3                99.999
 V_761586 traversal      auto               1.991                2.713      0.734                    0.759              2             -36.255                 7                  3                57.143
 V_761586 traversal     index               1.991                2.398      0.830                    0.877              2             -20.468                 7                  3                57.143
```
```
 workload variant  label_scan  composite_index_seek_verified forced_access_pass
V_1222558    scan        True                          False               True
V_1222558   index       False                           True               True
V_1222558    auto       False                           True               None
V_1587635    scan        True                          False               True
V_1587635   index       False                           True               True
V_1587635    auto       False                           True               None
V_1795887    scan        True                          False               True
V_1795887   index       False                           True               True
V_1795887    auto       False                           True               None
 V_761586    scan        True                          False               True
 V_761586   index       False                           True               True
 V_761586    auto       False                           True               None
```
Q6 automatic composite index seek confirmed from PROFILE details: True.

## Structural cost (logical counts, original and final separately)
```
        kind   final  original  change_pct
        node  605598    439540      37.780
relationship 1460369   1070426      36.429
```
The original and final graphs coexist; administrative markers excluded. Physical disk size and index maintenance costs not measured. Stage 05B property-count evidence describes the pre-enrichment graph only.

## Prior controlled ablations (separate experiment)
```
                  group          baseline          candidate                                          interpretation  baseline_median_ms  candidate_median_ms  speedup_x  median_paired_speedup_x  faster_rounds  time_reduction_pct  baseline_db_hits  candidate_db_hits  db_hit_reduction_pct access_checks_passed
         A_Q1_endpoints          original    clean_raw_lists source traversal + cleaned representation, not isolated            2825.968             1751.441      1.614                    1.661              7              38.023           4101787             946423                76.927                  NaN
         A_Q1_endpoints   clean_raw_lists clean_materialised             raw-list parsing vs materialised properties            1751.441              842.225      2.080                    2.044              7              51.912            946423             946365                 0.006                  NaN
         A_Q1_endpoints   clean_traversal clean_materialised  resolved endpoint traversal vs materialised properties            1313.893              842.225      1.560                    1.582              7              35.899           3145754             946365                69.916                  NaN
      B_Q3_season_index        clean_scan        clean_index                                    season index vs scan             370.140               56.122      6.595                    6.869              7              84.838            680360              98823                85.475                 True
      B_Q3_season_index        clean_scan         clean_auto                               automatic planner vs scan             370.140               60.349      6.133                    6.944              7              83.696            680360              98823                85.475                 True
  C_Q4_chronology_count clean_reconstruct        clean_edges                                chronology count control            2654.014              306.435      8.661                    8.642              7              88.454           1577371            2249624               -42.619                  NaN
  C_Q5_chronology_paths clean_reconstruct        clean_edges                                        chronology paths            3292.392             2179.779      1.510                    1.556              7              33.793           2208319            5230938              -136.874                  NaN
C_Q7_chronology_finance clean_reconstruct        clean_edges                              chronology financial pairs            4393.060              859.168      5.113                    5.277              7              80.443           3470215            2718071                21.674                  NaN
      D_Q6_before_index          original        prior_clean                           reproduce stage 05 regression             635.014              569.889      1.114                    0.996              3              10.256            666814             679002                -1.828                  NaN
      D_Q6_before_index       prior_clean      selected_scan                          typed predicates / scope guard             569.889              235.110      2.424                    2.528              7              58.745            679002             666839                 1.791                  NaN
      D_Q6_before_index          original      selected_scan                     revised financial query vs original             635.014              235.110      2.701                    2.702              7              62.976            666814             666839                -0.004                  NaN
        D_Q6_with_index     selected_scan     selected_index                 composite index isolated in same schema             197.346               28.864      6.837                    7.061              7              85.374            666839              23925                96.412                 True
        D_Q6_with_index     selected_scan      selected_auto                               automatic planner vs scan             197.346               29.512      6.687                    6.599              7              85.046            666839              23925                96.412                 True
        D_Q6_with_index          original      selected_auto                    practical end-to-end financial query             478.164               29.512     16.202                   16.688              7              93.828            666814              23925                96.412                  NaN
```

## External enrichment and temporal scope
{"both": 35097, "both_full_followup": 31616, "post": 49799, "pre": 45245}
315,474 original transfers; coverage counts are non-exclusive. Caribou valuations are EUR market estimates, not GBP transfer prices. Strict pre/post 365-day windows exclude same-day observations and cap follow-up at 2017-08-27. Full follow-up window does not guarantee complete reporting. Selection may be biased toward well-covered players. Birth dates are candidates corroborated by available evidence, not independent ground truth.

## Model decisions
```
                                                decision                                   status                                                                                                                                      rationale
                     Conservative club entity resolution                                     Keep                                     5,253 strong aliases consolidated; ambiguous IDs kept distinct; candidate IDs are not resolved identities.
                                         Player identity                        Keep raw identity                   29 duplicate numeric-ID groups not merged; external matching restricted to unique numeric identities and corroborated names.
                               Typed fee and date fields                                     Keep             Preserve raw strings and timestamps; unknown fees are not zero; London civil date is a candidate, not established source timezone.
                        Materialised endpoint properties                                     Keep                                                             05B same-output comparisons of materialised IDs vs raw-list parsing and traversal.
                                           NEXT_OBSERVED                                     Keep 224,106 unique-timestamp consecutive observed pairs; not proof of continuous contractual ownership; tied timestamps excluded; gaps may remain.
                            Core constraints and indexes                                     Keep                                         Uniqueness, season filters, raw player lookup, date; do not claim every index improves every workload.
                               Financial composite index                                     Keep                         05B isolated benefit and exact equality for 11,962 ordinary positive GBP transfer events; now permanent; see final Q6.
                                            External DOB                           Keep candidate                                                       83,731 consistent accepted dates; provenance preserved, original transfer age unchanged.
                               Caribou market valuations                                     Keep                            171,311 EUR observations for 18,631 players; historical dated nodes, not transaction fees; see 07 exact validation.
                               Valuation composite index Provisional pending access-path evidence                                                    Keep in current graph; report scan/index and traversal comparisons; no schema writes in 08.
                                       Salimt valuations                                    Defer                                                                               Currency unverified and same-day conflicts; not combined as EUR.
                       Historical league and performance                                    Defer                           League season conventions/classification not sufficiently validated; performance low coverage/temporal leakage risk.
External fee replacements, new transfer events, injuries                  Exclude for shared core                                                             Insufficient confidence or relevance; preserve scope of original event population.
               GDS, individual ranking and causal claims                                    Defer               Choose methods in individual analysis; valuation changes or gross fee differences are not causal sporting success or net profit.
```

## Limitations
Warm-cache results from a single machine and shared store; no cold-cache or isolated physical-store benchmark. Seven repetitions show local variability, not generalizable statistical inference. Q2 is a single-player control; Q4 is count-only and may benefit from internal operators; Q1/Q5 use numeric candidate IDs; Q7 gross difference is not net profit. DB hits are logical operations, not disk reads. The index experiment is narrow. Do not mix timings from separate runs as a controlled speedup. No changes were made to the database in stage 08. Group merge and individual analyses are outstanding.

## Figures
final_schema.svg, final_speedups.svg, final_latency.svg. Optional final_latency.png.

## Sources
Caribou: https://github.com/dcaribou/transfermarkt-datasets
Salimt: https://github.com/salimt/football-datasets
SPTD: https://www.kaggle.com/datasets/otaviofbrito/soccer-player-transfer-dataset
See source_provenance.json and the verified prior bundles for exact input snapshots.

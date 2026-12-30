# Local data and database setup

The checked-in tables support inspection without database access. To reproduce the analysis, obtain the authorised course Neo4j store and its matching transaction logs, the group's BDMM_Reorganized data bundle and the historical FIFA file. A clone alone cannot reconstruct the course database.

## Input layout

Set `BDMM_DATA_ROOT` to the directory containing the following items before starting Jupyter. The code detects the original Mac layout two levels above this repository, then falls back to ignored `data/local/` inside the repository.

```text
BDMM_Reorganized/
  cleaning_staging/
  graph_design_review/
  external_enrichment_refinement_review/
  external_data/
  external_salimmt/
  external_sptd/
  graph_ablation_review/
External Data/
  male_players.csv
Football_Neo4j/
  TaskB/
    ecb.csv
```

Keep the complete group bundle for shared work. Several notebooks validate previous stages using exact file hashes. New downloads may differ. The ECB directory above holds a CSV input and does not need to be the installation directory of the database server.

```bash
export BDMM_DATA_ROOT="/path/to/course-workspace"
mkdir -p "$BDMM_DATA_ROOT/Football_Neo4j/TaskB"
curl --fail --location "$(cat data/ecb-url.txt)" --output "$BDMM_DATA_ROOT/Football_Neo4j/TaskB/ecb.csv"
```

Use the download command only when the file is absent. It writes the named CSV.

## Database stages

- If B05's enriched graph is available, proceed directly to the notebook. The original course graph has Player, Club, Transfer and Country labels. A Movies graph is incompatible.
- For a rebuild use an isolated copy of the course graph. Follow the shared notebooks in numerical order, including intermediate lettered stages. Use the group's supplied intermediate evidence where a stage depends on development exports. Stage 04 builds the clean graph. Stage 05B tests a temporary index. Stage 07 adds birth dates and market valuations. Stage 08 validates the shared graph before Task B changes its schema. Retain the original group data and manifests.
- For a validated stage 07 graph without Task B, first run `python scripts/preparation/prepare.py`. After a backup and confirmation of the correct local server, run `python scripts/integration/integrate.py --apply` once. This adds constraints, snapshot nodes, youth affiliations and exchange rates. Run the same script without the flag to validate. Do not use Python's optimisation flag because the checks use assertions.
- B05 computes later loan and academy expansions in memory. Those extensions do not require new writes to the graph.

## Provenance

- Course-supplied football transfer graph and group preparation artifacts.
- [Caribou Transfermarkt datasets](https://github.com/dcaribou/transfermarkt-datasets) for lineups, appearances and historical valuations.
- [Salimt football datasets](https://github.com/salimt/football-datasets) for team affiliations, performances and transfer histories.
- [Soccer player transfer dataset](https://www.kaggle.com/datasets/otaviofbrito/soccer-player-transfer-dataset) for shared identity checks.
- Historical FIFA male_players.csv from the local project bundle, September 2014–2016 snapshots. Confirm the edition and redistribution rights with the provider.
- [ECB GBP per EUR daily reference rates](https://data.ecb.europa.eu/data/datasets/EXR/EXR.D.GBP.EUR.SP00.A). The [download URL](ecb-url.txt) starts in December 2009 so the first January 2010 transfers can use an earlier published rate.

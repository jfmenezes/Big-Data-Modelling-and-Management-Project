# Big Data Modelling and Management

This coursework uses Neo4j and Python to study football careers and investment decisions from January 2010 through August 2017. The group prepared a common graph. Task A explores player pathways. Task B examines player resale, contract exposure, transfer pricing and club development.

**Start with [B05 · Football investment analysis](notebooks/task_b/B05_Coverage_Review.ipynb).** Its saved tables and charts can be read without running Neo4j. Section 11 contains the latest results. [Club ranking](results/task_b/B05/Ranking.csv) · [Eligibility audit](results/task_b/B05/Eligibility.csv) · [Remaining gaps](results/task_b/B05/Remaining.csv)

## How to read the results

| Comparison | Clubs | Evidence |
| --- | ---: | --- |
| Original screen | 42 | Direct paid resales and explicit age-group teams |
| Loan and academy expansion | 67 | Corroborated loan returns and additional youth and reserve records |
| Latest screen | 72 | Additional club-family checks and reserve-team aliases |

The 2016 squad screen admits 251 clubs. Each ranked club needs at least 18 valued players, expiry coverage for 90% of value, 10 qualifying purchases, 3 observed paid resales within two years and 5 development pathways. The balanced score weights squad assets and contracts at 35%, trading at 40% and academy development at 25%.

These historical scores support a shortlist. Fees are incomplete, FIFA values are estimates, and reserve appearances only approximate academy development. The early robustness tests use the original 42 clubs. Re-estimate uncertainty before drawing conclusions about the expanded ranking. Gross resale gains exclude wages, commissions and ownership costs.

## Project map

| Location | Contents |
| --- | --- |
| [Shared notebooks](notebooks/shared/) | Source checks, graph design, implementation, enrichment and benchmarks |
| [Task A](notebooks/task_a/) | Preliminary career exploration |
| [Task B](notebooks/task_b/) | Initial exploration, executed B05 and earlier iterations in history |
| [Development](notebooks/development/) | Supporting experiments and the original reorganisation record |
| [Scripts](scripts/) | Prepare local inputs and validate or import the Task B extension |
| [Shared results](results/shared/) | Reference integrity, schema and performance tables |
| [Task B results](results/task_b/) | Club-level evidence from B04 and B05 |
| [Shared graph report](reports/shared_graph.md) | Group validation report and original benchmark environment |

![Shared graph schema before Task B enrichment](figures/final_schema.svg)

## Run the analysis

1. Obtain the course data and the prepared football graph as described in [Data setup](data/README.md). A fresh clone includes saved outputs only.
2. Start the football Neo4j server. The local default is `bolt://127.0.0.1:17687`, database and user `neo4j`. Set `FOOTBALL_URI` if your server differs. Confirm the target before entering credentials.
3. From the repository root, create a Python environment. The reference setup uses Python 3.14, Neo4j Community 2026.10.1 and Java 21.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab
```

Open B05 and run all cells with the project kernel. Enter the password at the prompt. B05 and the scripts can also read a session-only `FOOTBALL_PASSWORD`. Never save a password in a notebook or commit a secrets file.

B05 reads the graph and writes local evidence to `results/generated/B05_evidence/`. The committed results are reference snapshots. The individual analysis requires the private course files even with a running database. The shared build notebooks can write to Neo4j and the source directory. Use a separate working copy and a backed-up database for those stages.

## Check the data

With the shared graph and local inputs ready, run these from the project root.

```bash
python scripts/preparation/prepare.py
python scripts/integration/integrate.py
```

The first command prepares ignored JSON files in `data/generated/`. The second verifies an already enriched database. See [Data setup](data/README.md) for the one-time import. Review staged notebook outputs before sharing. Respect the course collaboration rules and original data licences.

# EXP 12 - Cloud-based data pipeline tools, applied to the Log Triage pipeline

| Tool | Provider | Processing model | Type | Typical use | Pricing basis | Role for our log pipeline |
|---|---|---|---|---|---|---|
| Cloud Data Fusion | Google Cloud | Visual, code-free ETL/ELT (CDAP) | Managed | Integration pipelines without much code | Per-hour instance + runtime | Drag-and-drop version of ingest -> normalize -> load |
| Dataproc | Google Cloud | Managed Spark / Hadoop clusters | Managed cluster | Large batch processing, ML | Per-second vCPU/memory | Runs `spark_features.py` on millions of log lines |
| AWS Glue | AWS | Serverless Spark ETL + Data Catalog | Serverless | Data prep and cataloging | Per DPU-hour | Crawls log buckets, runs normalization at scale |
| Azure Data Factory | Microsoft Azure | ETL/ELT orchestration (pipelines, activities) | Managed | Hybrid on-prem + cloud workflows | Per activity run + data movement | Schedules the pipeline; pulls on-prem firewall logs |

Pipeline on the cloud: log sources -> ingestion (storage bucket) -> Glue/Dataproc (normalize, correlate) -> warehouse (BigQuery/Redshift/Synapse) -> BI dashboard.
Choice for this project: Glue or Dataproc (Spark, scales with log volume); Data Factory if firewall logs stay on-premise.
Summary: all four are managed services that remove infrastructure upkeep; Data Fusion and Data Factory are visual, Dataproc and Glue are Spark-based, Glue is serverless, Dataproc uses ephemeral clusters. Choice depends on team skills, data volume/velocity, existing cloud and budget.

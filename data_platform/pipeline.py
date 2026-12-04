"""Local Spark/Delta medallion pipeline over the PropertyOps work-order contract."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from app.etl import transform

def run(source: Path, root: Path):
    from pyspark.sql import SparkSession, functions as F, types as T
    from delta import configure_spark_with_delta_pip
    raw = source.read_bytes()
    records = json.loads(raw)
    if not isinstance(records, list):
        raise ValueError("Expected an array of work orders")
    rows = transform(records)
    digest = hashlib.sha256(raw).hexdigest()
    target = root.resolve() / digest
    target.mkdir(parents=True, exist_ok=True)
    builder = (SparkSession.builder.master("local[2]").appName("PropertyOps")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.session.timeZone", "UTC"))
    spark = configure_spark_with_delta_pip(builder).getOrCreate()
    try:
        # Only contract fields are retained: never persist arbitrary resident attributes.
        bronze = spark.createDataFrame([(r["id"], json.dumps(r, sort_keys=True), digest) for r in rows],
            ["id", "payload", "source_sha256"])
        bronze.write.format("delta").mode("overwrite").save(str(target / "bronze"))
        schema = "id string, property_id string, category string, priority string, status string, created_at string, closed_at string, cost double"
        silver = (spark.read.format("delta").load(str(target / "bronze"))
            .select(F.from_json("payload", schema).alias("row")).select("row.*")
            .withColumn("created_at", F.to_timestamp("created_at"))
            .withColumn("closed_at", F.to_timestamp("closed_at"))
            .withColumn("cost", F.col("cost").cast(T.DecimalType(18, 2))))
        if silver.filter(F.col("created_at").isNull() | F.col("cost").isNull() |
                         ((F.col("status") == "closed") & F.col("closed_at").isNull())).count():
            raise ValueError("Silver conversion failed")
        silver.write.format("delta").mode("overwrite").save(str(target / "silver"))
        gold = (spark.read.format("delta").load(str(target / "silver"))
            .groupBy("property_id", "category").agg(
                F.count("*").alias("orders"),
                F.sum(F.when(F.col("status") == "open", 1).otherwise(0)).alias("open_orders"),
                F.sum(F.when((F.col("status") == "open") & (F.col("priority") == "urgent"), 1).otherwise(0)).alias("urgent_open"),
                F.sum("cost").alias("total_cost")))
        gold.write.format("delta").mode("overwrite").save(str(target / "gold"))
        metrics = [r.asDict() for r in gold.orderBy("property_id", "category").collect()]
        if sum(r["orders"] for r in metrics) != len(rows):
            raise ValueError("Gold reconciliation failed")
        manifest = {"source_sha256": digest, "published_at": datetime.now(timezone.utc).isoformat(),
                    "validated_orders": len(rows), "grain": "property_id + category",
                    "classification": "synthetic demo only", "metrics": metrics}
        # Publish only after all layers and reconciliation succeed.
        import os
        import tempfile
        with tempfile.NamedTemporaryFile(mode="w", dir=root, delete=False, encoding="utf-8") as f:
            json.dump(manifest, f, default=str, indent=2, allow_nan=False)
            temp = f.name
        os.replace(temp, root / "latest.json")
        return manifest
    finally:
        spark.stop()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("lakehouse"))
    args = parser.parse_args()
    print(json.dumps(run(args.source, args.output), default=str, indent=2))

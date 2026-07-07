from pathlib import Path

import pytest

from data_fabric_patterns.generators.ddl import DDLGenerator
from data_fabric_patterns.ingestion.spec import (
    build_airflow_dag_id,
    load_pipeline_spec,
)


EXAMPLE = Path(__file__).resolve().parents[1] / "examples/insurance-finance/pipeline.yaml"


def test_load_pipeline_spec_validates_required_fields() -> None:
    spec = load_pipeline_spec(EXAMPLE)
    assert spec.pipeline_id == "insurance_claims_bronze"
    assert spec.source.domain == "insurance_finance"
    assert spec.target.layer == "bronze"
    assert len(spec.columns) == 6


def test_build_airflow_dag_id_follows_convention() -> None:
    spec = load_pipeline_spec(EXAMPLE)
    assert build_airflow_dag_id(spec) == "ingest__insurance_finance__insurance_claims_bronze"


def test_ddl_generator_renders_create_table() -> None:
    spec = load_pipeline_spec(EXAMPLE)
    ddl = DDLGenerator().render_create_table(spec)
    assert "CREATE TABLE IF NOT EXISTS fabric_dev.bronze_insurance.claims" in ddl
    assert "USING DELTA" in ddl
    assert "PARTITIONED BY (claim_id)" in ddl
    assert "'domain' = 'insurance_finance'" in ddl


def test_ddl_generator_renders_merge_statement() -> None:
    spec = load_pipeline_spec(EXAMPLE)
    merge_sql = DDLGenerator().render_merge_statement(spec, "staging.claims")
    assert "MERGE INTO fabric_dev.bronze_insurance.claims" in merge_sql
    assert "ON target.claim_id = source.claim_id" in merge_sql


def test_invalid_pipeline_id_raises() -> None:
    from data_fabric_patterns.ingestion.spec import IngestionPipelineSpec, IngestionSource, IngestionTarget

    with pytest.raises(ValueError):
        IngestionPipelineSpec(
            pipeline_id="bad id!",
            source=IngestionSource(
                name="s", format="csv", path="/tmp", domain="d", owner_team="t"
            ),
            target=IngestionTarget(catalog="c", schema_name="s", table="t"),
            columns=[],
        )

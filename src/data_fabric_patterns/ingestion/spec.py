from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator


class ColumnSpec(BaseModel):
    name: str
    data_type: str
    nullable: bool = True
    description: str = ""


class IngestionSource(BaseModel):
    name: str
    format: str = Field(description="csv, parquet, json, jdbc")
    path: str
    domain: str
    owner_team: str
    pii_fields: list[str] = Field(default_factory=list)


class IngestionTarget(BaseModel):
    catalog: str
    schema_name: str
    table: str
    layer: str = Field(description="bronze, silver, or gold")
    table_format: str = "delta"


class IngestionPipelineSpec(BaseModel):
    pipeline_id: str
    description: str = ""
    schedule: str = "0 6 * * *"
    source: IngestionSource
    target: IngestionTarget
    columns: list[ColumnSpec]
    incremental_key: str | None = None
    tags: list[str] = Field(default_factory=list)

    @field_validator("pipeline_id")
    @classmethod
    def validate_pipeline_id(cls, value: str) -> str:
        if not value.replace("_", "").replace("-", "").isalnum():
            raise ValueError("pipeline_id must be alphanumeric with _ or -")
        return value


def load_pipeline_spec(path: str | Path) -> IngestionPipelineSpec:
    """Load and validate a YAML pipeline specification."""
    content = Path(path).read_text(encoding="utf-8")
    data: dict[str, Any] = yaml.safe_load(content)
    return IngestionPipelineSpec.model_validate(data)


def build_airflow_dag_id(spec: IngestionPipelineSpec) -> str:
    """Generate a standardised DAG id from a pipeline spec."""
    return f"ingest__{spec.source.domain}__{spec.pipeline_id}"


def build_task_group_name(spec: IngestionPipelineSpec) -> str:
    return f"{spec.target.layer}_{spec.target.table}"

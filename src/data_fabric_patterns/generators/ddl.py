from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from data_fabric_patterns.ingestion.spec import IngestionPipelineSpec


class DDLGenerator:
  """Generate lakehouse DDL from pipeline specifications."""

  def __init__(self, templates_dir: str | Path | None = None) -> None:
    base = Path(templates_dir) if templates_dir else Path(__file__).parent / "templates"
    self._env = Environment(
      loader=FileSystemLoader(base),
      autoescape=select_autoescape(enabled_extensions=()),
      trim_blocks=True,
      lstrip_blocks=True,
    )

  def render_create_table(self, spec: IngestionPipelineSpec, if_not_exists: bool = True) -> str:
    template = self._env.get_template("create_table.sql.j2")
    return template.render(
      spec=spec,
      if_not_exists=if_not_exists,
      full_table_name=f"{spec.target.catalog}.{spec.target.schema_name}.{spec.target.table}",
    )

  def render_merge_statement(self, spec: IngestionPipelineSpec, staging_table: str) -> str:
    if not spec.incremental_key:
      raise ValueError("incremental_key is required for merge statements")
    template = self._env.get_template("merge_table.sql.j2")
    return template.render(
      spec=spec,
      staging_table=staging_table,
      full_table_name=f"{spec.target.catalog}.{spec.target.schema_name}.{spec.target.table}",
    )

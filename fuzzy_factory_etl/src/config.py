from __future__ import annotations
from pydantic import BaseModel
import yaml
from pathlib import Path

class ProjectCfg(BaseModel):
    name: str = "fuzzy_factory_etl"
    timezone: str = "UTC"

class PathsCfg(BaseModel):
    raw_dir: str = "data/raw"
    clean_dir: str = "data/clean"
    warehouse_path: str = "warehouse/warehouse.duckdb"

class LoadCfg(BaseModel):
    overwrite: bool = True
    parquet_compression: str = "zstd"

class Config(BaseModel):
    project: ProjectCfg = ProjectCfg()
    paths: PathsCfg = PathsCfg()
    load: LoadCfg = LoadCfg()

def load_config(path: str | Path = "config.yaml") -> Config:
    p = Path(path)
    data = yaml.safe_load(p.read_text())
    return Config.model_validate(data)

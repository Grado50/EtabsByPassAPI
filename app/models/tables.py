from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


# ─── Snapshot ─────────────────────────────────────────────────────────────────

class Snapshot(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_name: str = Field(index=True)   # nombre del archivo sin extensión
    model_path: str                          # ruta completa — solo referencia
    synced_at: datetime
    units: str


# ─── Geometría ────────────────────────────────────────────────────────────────

class Story(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    elevation: float
    height: float
    is_master: bool


class Joint(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    x: float
    y: float
    z: float


class JointRestraint(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    joint_name: str
    ux: bool
    uy: bool
    uz: bool
    rx: bool
    ry: bool
    rz: bool


# ─── Elementos estructurales ──────────────────────────────────────────────────

class Frame(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    type_design: int
    name: str
    joint_i: str
    joint_j: str
    section: str


class Area(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    joints: str     # JSON: ["J1","J2","J3","J4"]
    section: str


# ─── Propiedades ──────────────────────────────────────────────────────────────

class Material(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    type_name: str      # Steel | Concrete | Rebar | Other
    E: float
    nu: float           # Poisson
    weight: float       # peso unitario


class SectionFrame(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    material: str
    shape: str          # Rectangular | Circle | ISection | Other
    dims: str           # JSON: {"d":0.3,"b":0.3} | {"d":0.5,"bf":0.2,"tf":0.01,"tw":0.008}


class SectionArea(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    material: str
    type_name: str      # Slab | Wall
    thickness: float


# ─── Cargas (definición) ──────────────────────────────────────────────────────

class LoadPattern(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    type_name: str
    self_weight_factor: float


class LoadCase(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    type_name: str
    type_code: int


class LoadCombo(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    type_name: str
    cases: str  # JSON: [{"case":"CM","factor":1.4}, ...]


# ─── Organización ─────────────────────────────────────────────────────────────

class EtabsGroup(SQLModel, table=True):
    __tablename__ = "etabs_group"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    name: str
    elements: str   # JSON: [{"type":"Frame","name":"V1"}, ...]


# ─── Resultados de análisis (Fase 2) ──────────────────────────────────────────

class ResultFrameForce(SQLModel, table=True):
    __tablename__ = "result_frame_force"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    frame_name: str = Field(index=True)
    load_case: str = Field(index=True)
    step_type: str
    step_num: float
    station: float   # distancia desde extremo I
    P: float         # axial
    V2: float        # cortante local 2
    V3: float        # cortante local 3
    T: float         # torsión
    M2: float        # momento local 2
    M3: float        # momento local 3


class ResultJointReact(SQLModel, table=True):
    __tablename__ = "result_joint_react"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    joint_name: str = Field(index=True)
    load_case: str = Field(index=True)
    step_type: str
    step_num: float
    F1: float
    F2: float
    F3: float
    M1: float
    M2: float
    M3: float


class ResultModalPeriod(SQLModel, table=True):
    __tablename__ = "result_modal_period"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    load_case: str   # nombre del caso modal
    mode_num: int
    period: float
    frequency: float
    circ_freq: float


class ResultBaseReact(SQLModel, table=True):
    __tablename__ = "result_base_react"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    load_case: str = Field(index=True)
    step_type: str
    step_num: float
    FX: float
    FY: float
    FZ: float
    MX: float
    MY: float
    MZ: float


class ResultStoryDrift(SQLModel, table=True):
    __tablename__ = "result_story_drift"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    story: str = Field(index=True)
    load_case: str = Field(index=True)
    step_type: str
    step_num: float
    direction: str   # "X" | "Y"
    drift: float


# ─── Diseño estructural (Fase 3) ──────────────────────────────────────────────

class DesignConcreteBeam(SQLModel, table=True):
    __tablename__ = "design_concrete_beam"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    frame_name: str = Field(index=True)
    station: float
    long_bot: float    # área acero long. inferior requerida (unidades del modelo)
    long_top: float    # área acero long. superior requerida
    shear_av_s: float  # Av/s requerido (área / longitud)


class DesignConcreteColumn(SQLModel, table=True):
    __tablename__ = "design_concrete_column"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    frame_name: str = Field(index=True)
    station: float
    pmm_combo: str     # combinación gobernante PMM
    pmm_area: float    # área longitudinal total requerida
    v_major_combo: str
    av_major: float    # Av/s cortante dirección mayor
    v_minor_combo: str
    av_minor: float    # Av/s cortante dirección menor
    error_summary: str
    warning_summary: str


class DesignSteelFrame(SQLModel, table=True):
    __tablename__ = "design_steel_frame"
    id: Optional[int] = Field(default=None, primary_key=True)
    snapshot_id: int = Field(foreign_key="snapshot.id", index=True)
    frame_name: str = Field(index=True)
    station: float
    dcr_total: float      # DCR gobernante (MyDCRatio)
    pmm_combo: str        # combinación gobernante PMM
    v_major_dcr: float
    v_major_combo: str
    v_minor_dcr: float
    v_minor_combo: str
    error_summary: str
    warning_summary: str

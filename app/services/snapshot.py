"""Orquesta el fetch completo del modelo ETABS y lo persiste en SQLite."""
import os
import json
from datetime import datetime, timezone
from sqlmodel import Session
from app.services.etabs import get_sap_model, etabs_lock
from app.services.db import engine
from app.models.tables import (
    Snapshot, Story, Joint, JointRestraint, Frame, Area,
    Material, SectionFrame, SectionArea,
    LoadPattern, LoadCase, LoadCombo, EtabsGroup,
    ResultFrameForce, ResultJointReact, ResultModalPeriod,
    ResultBaseReact, ResultStoryDrift,
    DesignConcreteBeam, DesignConcreteColumn, DesignSteelFrame,
)

# ─── Mapas de códigos ETABS ───────────────────────────────────────────────────

UNITS_MAP = {
    1: "lb-in-F", 2: "lb-ft-F", 3: "kip-in-F", 4: "kip-ft-F",
    5: "kN-mm-C", 6: "kN-m-C", 7: "kgf-mm-C", 8: "kgf-m-C",
    9: "N-mm-C", 10: "N-m-C", 11: "Ton-mm-C", 12: "Ton-m-C",
    13: "kN-cm-C", 14: "kgf-cm-C", 15: "N-cm-C", 16: "Ton-cm-C",
}

MATERIAL_TYPES = {
    1: "Steel", 2: "Concrete", 3: "NoDesign",
    4: "Aluminum", 5: "ColdFormed", 6: "Rebar", 7: "Tendon",
}

LOAD_PATTERN_TYPES = {
    1: "Dead", 2: "SuperDead", 3: "Live", 4: "ReduceLive",
    5: "Quake", 6: "Wind", 7: "Snow", 8: "Other",
    11: "Temperature", 25: "Other",
}

LOAD_CASE_TYPES = {
    1: "Linear Static", 2: "Nonlinear Static", 3: "Modal",
    4: "Response Spectrum", 5: "Linear Time History",
    6: "Nonlinear Time History", 7: "Linear Buckling",
}

COMBO_TYPES = {
    0: "Linear Add", 1: "Envelope",
    2: "Absolute Add", 3: "SRSS", 4: "Range Add",
}


# ─── Función principal ────────────────────────────────────────────────────────

def run_sync() -> dict:
    """Lee todo el modelo abierto en ETABS y lo persiste. Devuelve resumen."""
    with etabs_lock:
        sap = get_sap_model()

        model_path = sap.GetModelFilename(False) or ""
        filename = os.path.basename(model_path)
        project_name = os.path.splitext(filename)[0] or "sin_nombre"
        units = UNITS_MAP.get(sap.GetPresentUnits(), "desconocido")

        with Session(engine) as session:
            snap = Snapshot(
                project_name=project_name,
                model_path=model_path,
                synced_at=datetime.now(timezone.utc),
                units=units,
            )
            session.add(snap)
            session.flush()
            sid = snap.id

            phase1 = {
                "stories":        _sync_stories,
                "joints":         _sync_joints,
                "frames":         _sync_frames,
                "areas":          _sync_areas,
                "positions":      _sync_positions,
                "materials":      _sync_materials,
                "sections_frame": _sync_sections_frame,
                "sections_area":  _sync_sections_area,
                "load_patterns":  _sync_load_patterns,
                "load_cases":     _sync_load_cases,
                "load_combos":    _sync_load_combos,
                "groups":         _sync_groups,
            }

            phase2 = {
                "results_frame_forces": _sync_results_frame_force,
                "results_reactions":    _sync_results_joint_react,
                "results_base_react":   _sync_results_base_react,
                "results_modal":        _sync_results_modal,
                "results_story_drifts": _sync_results_story_drift,
            }

            phase3 = {
                "design_concrete": _sync_design_concrete,
                "design_steel":    _sync_design_steel,
            }

            summary = {}
            for key, fn in phase1.items():
                try:
                    summary[key] = fn(sap, session, sid)
                except Exception as exc:
                    summary[key] = f"error: {exc}"

            _setup_cases_for_output(sap)

            for key, fn in phase2.items():
                try:
                    summary[key] = fn(sap, session, sid)
                except Exception as exc:
                    summary[key] = f"error: {exc}"

            for key, fn in phase3.items():
                try:
                    summary[key] = fn(sap, session, sid)
                except Exception as exc:
                    summary[key] = f"error: {exc}"

            session.commit()

            # Capturar dentro del bloque — después del commit el objeto
            # queda "detached" y acceder a sus atributos lanza DetachedInstanceError
            synced_at_iso = snap.synced_at.isoformat()

    return {
        "snapshot_id": sid,
        "project_name": project_name,
        "synced_at": synced_at_iso,
        "units": units,
        "summary": summary,
    }


# ─── Batches individuales ─────────────────────────────────────────────────────

def _sync_stories(sap, session: Session, sid: int) -> int:
    ret = sap.Story.GetStories()
    if ret[-1] != 0:
        return 0
    count, names, elevations, heights, is_master = ret[0], ret[1], ret[2], ret[3], ret[4]
    for i in range(count):
        session.add(Story(
            snapshot_id=sid, name=names[i],
            elevation=elevations[i], height=heights[i], is_master=bool(is_master[i]),
        ))
    return count


def _sync_joints(sap, session: Session, sid: int) -> int:
    ret = sap.PointObj.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        coord = sap.PointObj.GetCoordCartesian(name)
        if coord[-1] == 0:
            session.add(Joint(snapshot_id=sid, name=name, x=coord[0], y=coord[1], z=coord[2]))

        rest = sap.PointObj.GetRestraint(name)
        if rest[-1] == 0:
            r = rest[0]
            # Solo persiste joints que tienen alguna restricción
            if any(r):
                session.add(JointRestraint(
                    snapshot_id=sid, joint_name=name,
                    ux=bool(r[0]), uy=bool(r[1]), uz=bool(r[2]),
                    rx=bool(r[3]), ry=bool(r[4]), rz=bool(r[5]),
                ))
    return count


def _sync_frames(sap, session: Session, sid: int) -> int:
    ret = sap.FrameObj.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        pts = sap.FrameObj.GetPoints(name)
        sec = sap.FrameObj.GetSection(name)
        design_proc = sap.FrameObj.GetDesignProcedure(name)
        session.add(Frame(
            snapshot_id=sid, 
            name=name,
            type_design=design_proc[0] if design_proc[-1] == 0 else 0,
            joint_i=pts[0] if pts[-1] == 0 else "",
            joint_j=pts[1] if pts[-1] == 0 else "",
            section=sec[0] if sec[-1] == 0 else "",
        ))
    return count


def _sync_areas(sap, session: Session, sid: int) -> int:
    ret = sap.AreaObj.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        pts = sap.AreaObj.GetPoints(name)
        prop = sap.AreaObj.GetProperty(name)
        session.add(Area(
            snapshot_id=sid, name=name,
            joints=json.dumps(list(pts[1])) if pts[-1] == 0 else "[]",
            section=prop[0] if prop[-1] == 0 else "",
        ))
    return count

def _sync_positions(sap, session: Session, sid: int) -> int:
    ret = sap.PointObj.GetCoordCartesian()
    if ret[-1] != 0:
        return 0
    


def _sync_materials(sap, session: Session, sid: int) -> int:
    ret = sap.PropMaterial.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        iso = sap.PropMaterial.GetMPIsotropic(name)
        wt = sap.PropMaterial.GetWeightAndMass(name)
        mat = sap.PropMaterial.GetMaterial(name)
        session.add(Material(
            snapshot_id=sid, name=name,
            type_name=MATERIAL_TYPES.get(mat[0] if mat[-1] == 0 else 0, "Other"),
            E=iso[0] if iso[-1] == 0 else 0,
            nu=iso[1] if iso[-1] == 0 else 0,
            weight=wt[0] if wt[-1] == 0 else 0,
        ))
    return count


def _sync_sections_frame(sap, session: Session, sid: int) -> int:
    ret = sap.PropFrame.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        info = _read_section_frame(sap, name)
        session.add(SectionFrame(
            snapshot_id=sid, name=name,
            material=info["material"], shape=info["shape"],
            dims=json.dumps(info["dims"]),
        ))
    return count


def _read_section_frame(sap, name: str) -> dict:
    # Rectangular: (FileName, MatProp, T3-depth, T2-width, ..., error)
    ret = sap.PropFrame.GetRectangle(name)
    if ret[-1] == 0:
        return {"shape": "Rectangular", "material": ret[1], "dims": {"d": ret[2], "b": ret[3]}}

    # Circular: (FileName, MatProp, T3-diameter, ..., error)
    ret = sap.PropFrame.GetCircle(name)
    if ret[-1] == 0:
        return {"shape": "Circle", "material": ret[1], "dims": {"d": ret[2]}}

    # I-Section: (FileName, MatProp, T3, T2, tf, tw, t2b, tfb, ..., error)
    ret = sap.PropFrame.GetISection(name)
    if ret[-1] == 0:
        return {
            "shape": "ISection", "material": ret[1],
            "dims": {"d": ret[2], "bf_top": ret[3], "tf_top": ret[4], "tw": ret[5]},
        }

    return {"shape": "Other", "material": "", "dims": {}}


def _sync_sections_area(sap, session: Session, sid: int) -> int:
    ret = sap.PropArea.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        # Slab: (FileName, MatProp, Type, ThickPlate, ThickMembrane, ..., error)
        ret_s = sap.PropArea.GetSlab(name)
        if ret_s[-1] == 0:
            session.add(SectionArea(
                snapshot_id=sid, name=name,
                material=ret_s[1], type_name="Slab", thickness=ret_s[3],
            ))
            continue

        # Wall: (FileName, MatProp, Type, Thickness, ..., error)
        ret_w = sap.PropArea.GetWall(name)
        if ret_w[-1] == 0:
            session.add(SectionArea(
                snapshot_id=sid, name=name,
                material=ret_w[1], type_name="Wall", thickness=ret_w[3],
            ))
    return count


def _sync_load_patterns(sap, session: Session, sid: int) -> int:
    ret = sap.LoadPatterns.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        type_ret = sap.LoadPatterns.GetLoadType(name)
        mult_ret = sap.LoadPatterns.GetSelfWtMultiplier(name)
        session.add(LoadPattern(
            snapshot_id=sid, name=name,
            type_name=LOAD_PATTERN_TYPES.get(type_ret[0] if type_ret[-1] == 0 else 0, "Other"),
            self_weight_factor=mult_ret[0] if mult_ret[-1] == 0 else 0,
        ))
    return count


def _sync_load_cases(sap, session: Session, sid: int) -> int:
    ret = sap.LoadCases.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]

    # LoadCases no expone GetType() — inferimos el tipo consultando cada
    # colección específica y construyendo un mapa {nombre: (code, label)}.
    type_map = _build_case_type_map(sap)

    for name in names:
        type_code, type_name = type_map.get(name, (0, "Unknown"))
        session.add(LoadCase(
            snapshot_id=sid, name=name,
            type_code=type_code,
            type_name=type_name,
        ))
    return count


def _build_case_type_map(sap) -> dict:
    """Consulta cada sub-colección de LoadCases para mapear nombre → tipo."""
    result = {}
    checks = [
        (1, "Linear Static",     lambda: sap.LoadCases.StaticLinear.GetNameList()),
        (2, "Nonlinear Static",  lambda: sap.LoadCases.StaticNonlinear.GetNameList()),
        (3, "Modal",             lambda: sap.LoadCases.Modal.GetNameList()),
        (4, "Response Spectrum", lambda: sap.LoadCases.ResponseSpectrum.GetNameList()),
        (5, "Lin Time History",  lambda: sap.LoadCases.LinModal.GetNameList()),
        (6, "NL Time History",   lambda: sap.LoadCases.NonlinearDirectIntegration.GetNameList()),
        (7, "Buckling",          lambda: sap.LoadCases.Buckling.GetNameList()),
    ]
    for code, label, getter in checks:
        try:
            ret = getter()
            if ret[-1] == 0 and ret[0] > 0:
                for case_name in ret[1]:
                    result[case_name] = (code, label)
        except Exception:
            pass
    return result


def _sync_load_combos(sap, session: Session, sid: int) -> int:
    ret = sap.RespCombo.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        # GetType y GetCaseList pueden no existir según versión de ETABS
        try:
            type_ret = sap.RespCombo.GetType(name)
            type_code = type_ret[0] if type_ret[-1] == 0 else 0
            type_name = COMBO_TYPES.get(type_code, f"code:{type_code}")
        except AttributeError:
            type_name = "Unknown"

        try:
            cl = sap.RespCombo.GetCaseList(name)
            if cl[-1] == 0 and cl[0] > 0:
                # ETABS puede devolver (n, Name[], Type[], Factor[], retval)
                # o (n, Type[], Name[], Factor[], retval) según versión.
                # Detectamos cuál es cuál por el tipo del primer elemento.
                if isinstance(cl[1][0], str):
                    cases = [{"case": cl[1][i], "factor": float(cl[3][i])} for i in range(cl[0])]
                else:
                    cases = [{"case": str(cl[2][i]), "factor": float(cl[3][i])} for i in range(cl[0])]
            else:
                cases = []
        except AttributeError:
            cases = []

        session.add(LoadCombo(
            snapshot_id=sid, name=name,
            type_name=type_name,
            cases=json.dumps(cases),
        ))
    return count


def _sync_groups(sap, session: Session, sid: int) -> int:
    ret = sap.GroupDef.GetNameList()
    if ret[-1] != 0:
        return 0
    count, names = ret[0], ret[1]
    for name in names:
        assign = sap.GroupDef.GetAssignments(name)
        if assign[-1] == 0:
            elements = [{"type": str(assign[1][i]), "name": str(assign[2][i])} for i in range(assign[0])]
        else:
            elements = []
        session.add(EtabsGroup(
            snapshot_id=sid, name=name, elements=json.dumps(elements),
        ))
    return count


# ─── Fase 2: Resultados de análisis ──────────────────────────────────────────

def _setup_cases_for_output(sap) -> None:
    """Selecciona todos los casos y combos para output antes de leer resultados."""
    try:
        sap.Results.Setup.DeselectAllCasesAndCombosForOutput()
    except Exception:
        pass
    try:
        ret = sap.LoadCases.GetNameList()
        if ret[-1] == 0:
            for name in ret[1]:
                try:
                    sap.Results.Setup.SetCaseSelectedForOutput(name, True)
                except Exception:
                    pass
    except Exception:
        pass
    try:
        ret = sap.RespCombo.GetNameList()
        if ret[-1] == 0:
            for name in ret[1]:
                try:
                    sap.Results.Setup.SetComboSelectedForOutput(name, True)
                except Exception:
                    pass
    except Exception:
        pass


def _sync_results_frame_force(sap, session: Session, sid: int) -> int:
    # ret: (n, Obj[], ObjSta[], Elm[], ElmSta[], LoadCase[], StepType[], StepNum[], P[], V2[], V3[], T[], M2[], M3[], retval)
    ret_names = sap.FrameObj.GetNameList()
    if ret_names[-1] != 0:
        return 0
    names = ret_names[1]
    total = 0
    for name in names:
        ret = sap.Results.FrameForce(name, 0)  # 0 = Object
        if ret[-1] != 0 or ret[0] == 0:
            continue
        n = ret[0]
        for i in range(n):
            session.add(ResultFrameForce(
                snapshot_id=sid,
                frame_name=str(ret[1][i]),
                load_case=str(ret[5][i]),
                step_type=str(ret[6][i]),
                step_num=float(ret[7][i]),
                station=float(ret[2][i]),
                P=float(ret[8][i]),
                V2=float(ret[9][i]),
                V3=float(ret[10][i]),
                T=float(ret[11][i]),
                M2=float(ret[12][i]),
                M3=float(ret[13][i]),
            ))
            total += 1
    return total


def _sync_results_joint_react(sap, session: Session, sid: int) -> int:
    # Solo joints con restricciones son apoyo — tienen reacciones
    # ret: (n, Obj[], Elm[], LoadCase[], StepType[], StepNum[], F1[], F2[], F3[], M1[], M2[], M3[], retval)
    from sqlmodel import select as sqlselect
    restrained = session.exec(
        sqlselect(JointRestraint).where(JointRestraint.snapshot_id == sid)
    ).all()
    total = 0
    for jr in restrained:
        ret = sap.Results.JointReact(jr.joint_name, 0)  # 0 = Object
        if ret[-1] != 0 or ret[0] == 0:
            continue
        n = ret[0]
        for i in range(n):
            session.add(ResultJointReact(
                snapshot_id=sid,
                joint_name=str(ret[1][i]),
                load_case=str(ret[3][i]),
                step_type=str(ret[4][i]),
                step_num=float(ret[5][i]),
                F1=float(ret[6][i]),
                F2=float(ret[7][i]),
                F3=float(ret[8][i]),
                M1=float(ret[9][i]),
                M2=float(ret[10][i]),
                M3=float(ret[11][i]),
            ))
            total += 1
    return total


def _sync_results_base_react(sap, session: Session, sid: int) -> int:
    # ret: (n, LoadCase[], StepType[], StepNum[], FX[], FY[], FZ[], MX[], MY[], MZ[], GX[], GY[], GZ[], retval)
    ret = sap.Results.BaseReact()
    if ret[-1] != 0 or ret[0] == 0:
        return 0
    n = ret[0]
    for i in range(n):
        session.add(ResultBaseReact(
            snapshot_id=sid,
            load_case=str(ret[1][i]),
            step_type=str(ret[2][i]),
            step_num=float(ret[3][i]),
            FX=float(ret[4][i]),
            FY=float(ret[5][i]),
            FZ=float(ret[6][i]),
            MX=float(ret[7][i]),
            MY=float(ret[8][i]),
            MZ=float(ret[9][i]),
        ))
    return n


def _sync_results_modal(sap, session: Session, sid: int) -> int:
    # ret: (n, LoadCase[], StepType[], StepNum[], Period[], Frequency[], CircFreq[], EigenValue[], retval)
    ret = sap.Results.ModalPeriod()
    if ret[-1] != 0 or ret[0] == 0:
        return 0
    n = ret[0]
    for i in range(n):
        session.add(ResultModalPeriod(
            snapshot_id=sid,
            load_case=str(ret[1][i]),
            mode_num=int(ret[3][i]),
            period=float(ret[4][i]),
            frequency=float(ret[5][i]),
            circ_freq=float(ret[6][i]),
        ))
    return n


def _sync_results_story_drift(sap, session: Session, sid: int) -> int:
    # ret por story: (n, Story[], LoadCase[], StepType[], StepNum[], Direction[], Drift[], Label[], X[], Y[], Z[], retval)
    from sqlmodel import select as sqlselect
    stories = session.exec(
        sqlselect(Story).where(Story.snapshot_id == sid)
    ).all()
    total = 0
    for story in stories:
        try:
            ret = sap.Results.StoryDrift(story.name, 0)  # 0 = Object
            if ret[-1] != 0 or ret[0] == 0:
                continue
            n = ret[0]
            for i in range(n):
                session.add(ResultStoryDrift(
                    snapshot_id=sid,
                    story=str(ret[1][i]),
                    load_case=str(ret[2][i]),
                    step_type=str(ret[3][i]),
                    step_num=float(ret[4][i]),
                    direction=str(ret[5][i]),
                    drift=float(ret[6][i]),
                ))
                total += 1
        except Exception:
            pass
    return total


# ─── Fase 3: Diseño estructural ───────────────────────────────────────────────

def _build_material_type_map(session: Session, sid: int) -> dict:
    """Devuelve {frame_name: material_type_name} para todos los frames del snapshot."""
    from sqlmodel import select as sqlselect
    mat_by_name = {
        m.name: m.type_name
        for m in session.exec(sqlselect(Material).where(Material.snapshot_id == sid)).all()
    }
    sec_mat = {
        s.name: mat_by_name.get(s.material, "Other")
        for s in session.exec(sqlselect(SectionFrame).where(SectionFrame.snapshot_id == sid)).all()
    }
    return {
        f.name: sec_mat.get(f.section, "Other")
        for f in session.exec(sqlselect(Frame).where(Frame.snapshot_id == sid)).all()
    }


def _sync_design_concrete(sap, session: Session, sid: int) -> dict:
    """
    Lee resultados de diseño de concreto de ETABS.
    Requiere que el usuario haya corrido Design > Run Design Concrete Frame antes del sync.
    ret GetResultsBeam:   (n, Name[], Station[], LongBot[], LongTop[], Shear[], retval)
    ret GetResultsColumn: (n, Name[], Station[], PMMCombo[], PMMArea[],
                           VMajorCombo[], AVMajor[], VMinorCombo[], AVMinor[],
                           ErrorSummary[], WarningSummary[], retval)
    """
    mat_map = _build_material_type_map(session, sid)
    beams_total = 0
    cols_total = 0

    for frame_name, mat_type in mat_map.items():
        if mat_type not in ("Concrete", "Rebar"):
            continue

        # Intenta primero como viga
        try:
            ret = sap.DesignConcrete.GetResultsBeam(frame_name)
            if ret[-1] == 0 and ret[0] > 0:
                n = ret[0]
                for i in range(n):
                    session.add(DesignConcreteBeam(
                        snapshot_id=sid,
                        frame_name=str(ret[1][i]),
                        station=float(ret[2][i]),
                        long_bot=float(ret[3][i]),
                        long_top=float(ret[4][i]),
                        shear_av_s=float(ret[5][i]),
                    ))
                beams_total += n
                continue  # viga encontrada — omite intento como columna
        except Exception:
            pass

        # Intenta como columna
        try:
            ret = sap.DesignConcrete.GetResultsColumn(frame_name)
            if ret[-1] == 0 and ret[0] > 0:
                n = ret[0]
                for i in range(n):
                    session.add(DesignConcreteColumn(
                        snapshot_id=sid,
                        frame_name=str(ret[1][i]),
                        station=float(ret[2][i]),
                        pmm_combo=str(ret[3][i]),
                        pmm_area=float(ret[4][i]),
                        v_major_combo=str(ret[5][i]),
                        av_major=float(ret[6][i]),
                        v_minor_combo=str(ret[7][i]),
                        av_minor=float(ret[8][i]),
                        error_summary=str(ret[9][i]),
                        warning_summary=str(ret[10][i]),
                    ))
                cols_total += n
        except Exception:
            pass

    return {"beams": beams_total, "columns": cols_total}


def _sync_design_steel(sap, session: Session, sid: int) -> int:
    """
    Lee resultados de diseño de acero de ETABS.
    Requiere que el usuario haya corrido Design > Run Design Steel Frame antes del sync.
    ret GetResultsFrame: (n, Name[], Station[], MyDCRatio[], PMMCombo[],
                          VMajorDCRatio[], VMajorCombo[], VMinorDCRatio[], VMinorCombo[],
                          ErrorSummary[], WarningSummary[], retval)
    """
    mat_map = _build_material_type_map(session, sid)
    total = 0

    for frame_name, mat_type in mat_map.items():
        if mat_type != "Steel":
            continue
        try:
            ret = sap.DesignSteel.GetResultsFrame(frame_name)
            if ret[-1] != 0 or ret[0] == 0:
                continue
            n = ret[0]
            for i in range(n):
                session.add(DesignSteelFrame(
                    snapshot_id=sid,
                    frame_name=str(ret[1][i]),
                    station=float(ret[2][i]),
                    dcr_total=float(ret[3][i]),
                    pmm_combo=str(ret[4][i]),
                    v_major_dcr=float(ret[5][i]),
                    v_major_combo=str(ret[6][i]),
                    v_minor_dcr=float(ret[7][i]),
                    v_minor_combo=str(ret[8][i]),
                    error_summary=str(ret[9][i]),
                    warning_summary=str(ret[10][i]),
                ))
                total += 1
        except Exception:
            pass

    return total

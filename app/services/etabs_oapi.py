"""
Tipos Protocol para la OAPI de ETABS (CSI ETABSv1).

Uso:
    from app.services.etabs_oapi import SapModel

    def get_sap_model() -> SapModel: ...
    sap: SapModel = get_sap_model()
    sap.FrameObj.  # → autocomplete disponible

Notas sobre retornos:
  - Todos los métodos de lectura terminan con `retval: int` (0 = éxito, ≠0 = error).
  - Los arrays COM se devuelven como listas de Python por comtypes.
  - Las constantes de tipo (eItemType, eUnits, etc.) están documentadas
    como comentarios en cada método.
"""
from __future__ import annotations
from typing import Protocol


# ─────────────────────────────────────────────────────────────────────────────
# Sub-interfaces
# ─────────────────────────────────────────────────────────────────────────────

class StoryInterface(Protocol):
    def GetStories(self) -> tuple[int, list[str], list[float], list[float], list[bool], int]:
        """
        Devuelve todas las historias del modelo.
        Retorna: (NumberStories, Name[], Elevation[], Height[], IsMasterStory[], retval)
        """
        ...

    def GetGUID(self, Name: str) -> tuple[str, int]:
        """Retorna: (GUID, retval)"""
        ...

    def Count(self) -> int:
        """Número total de historias."""
        ...


class PointObjInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todos los joints (nodos) del modelo.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetCoordCartesian(self, Name: str, CSys: str = "Global") -> tuple[float, float, float, int]:
        """
        Coordenadas cartesianas de un joint.
        Retorna: (X, Y, Z, retval)  — en las unidades activas del modelo.
        """
        ...

    def GetCoordCylindrical(self, Name: str, CSys: str = "Global") -> tuple[float, float, float, int]:
        """Retorna: (R, Theta, Z, retval)"""
        ...

    def GetCoordSpherical(self, Name: str, CSys: str = "Global") -> tuple[float, float, float, int]:
        """Retorna: (R, a, b, retval)"""
        ...

    def GetRestraint(self, Name: str) -> tuple[list[bool], int]:
        """
        Restricciones de grados de libertad del joint.
        Retorna: ([U1,U2,U3,R1,R2,R3], retval)
        True = restringido.
        """
        ...

    def GetSpring(self, Name: str) -> tuple[list[float], int]:
        """
        Rigideces de resorte asignadas al joint.
        Retorna: ([U1,U2,U3,R1,R2,R3], retval)
        """
        ...

    def GetMass(self, Name: str) -> tuple[list[float], int]:
        """
        Masas asignadas al joint (6 GDL).
        Retorna: ([M1,M2,M3,R1,R2,R3], retval)
        """
        ...

    def GetLoadForce(
        self, Name: str, LoadPat: str, ItemType: int = 0
    ) -> tuple[int, list[str], list[str], list[int], list[float], list[float], list[float], list[float], list[float], list[float], int]:
        """
        Cargas de fuerza/momento aplicadas al joint.
        ItemType: 0=Object, 1=Group, 2=SelectedObjects
        Retorna: (n, PointName[], LoadPat[], CSys[], F1[], F2[], F3[], M1[], M2[], M3[], retval)
        """
        ...

    def GetLoadDispl(
        self, Name: str, LoadPat: str, ItemType: int = 0
    ) -> tuple[int, list[str], list[str], list[int], list[int], list[float], list[float], list[float], list[float], list[float], list[float], int]:
        """Cargas de desplazamiento impuesto. Retorna: (n, PointName[], LoadPat[], LCStep[], DOF[], U1[], U2[], U3[], R1[], R2[], R3[], retval)"""
        ...

    def GetSelected(self, Name: str) -> tuple[bool, int]:
        """Retorna: (Selected, retval)"""
        ...

    def GetLabelFromName(self, Name: str) -> tuple[str, str, int]:
        """Retorna: (Label, Story, retval)"""
        ...

    def GetNameFromLabel(self, Label: str, Story: str) -> tuple[str, int]:
        """Retorna: (Name, retval)"""
        ...

    def GetGroupAssign(self, Name: str) -> tuple[int, list[str], int]:
        """
        Grupos a los que pertenece el joint.
        Retorna: (NumberGroups, GroupName[], retval)
        """
        ...

    def Count(self) -> int:
        """Número total de joints."""
        ...


class FrameObjInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todos los elementos frame del modelo.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetPoints(self, Name: str) -> tuple[str, str, int]:
        """
        Joints extremos del frame.
        Retorna: (PointI, PointJ, retval)
        """
        ...

    def GetSection(self, Name: str) -> tuple[str, str, int]:
        """
        Sección asignada al frame.
        Retorna: (SectionName, AutoSelectList, retval)
        AutoSelectList vacío si no es auto-select.
        """
        ...

    def GetDesignProcedure(self, Name: str) -> tuple[int, int]:
        """
        Procedimiento de diseño del frame.
        Retorna: (MyType, retval)
        MyType: 1=Steel Frame Design, 2=Concrete Frame Design, 3=No Design
        """
        ...

    def GetLocalAxes(self, Name: str) -> tuple[float, bool, int]:
        """
        Ángulo de rotación del eje local y si está avanzado.
        Retorna: (Ang, Advanced, retval)
        """
        ...

    def GetLength(self, Name: str) -> tuple[float, int]:
        """
        Longitud del frame en las unidades activas.
        Retorna: (Length, retval)
        """
        ...

    def GetReleases(self, Name: str) -> tuple[list[bool], list[bool], list[float], list[float], int]:
        """
        Liberaciones de extremos.
        Retorna: (iI[6], iJ[6], kI[6], kJ[6], retval)
        True = liberado.
        """
        ...

    def GetOutputStations(self, Name: str) -> tuple[int, int, float, bool, bool, int]:
        """
        Configuración de estaciones de output del frame.
        Retorna: (MyType, MaxStations, MinStaDist, NoOutPutAndDesignAtElementEnds, NoOutPutAndDesignAtPointLoads, retval)
        MyType: 1=MinNumSta, 2=MaxStaSpacing
        """
        ...

    def GetModifiers(self, Name: str) -> tuple[list[float], int]:
        """
        Modificadores de propiedades de sección (8 valores).
        Retorna: ([CrossSectArea,ShearV2,ShearV3,Torsion,BendingM2,BendingM3,MassModifier,WeightModifier], retval)
        """
        ...

    def GetInsertionPoint(self, Name: str) -> tuple[int, int, bool, bool, list[float], list[float], str, int]:
        """Retorna: (CardinalPt, Mirror2, StiffTransform, ZeroCoord, I_Offset[], J_Offset[], CSys, retval)"""
        ...

    def GetLoadDistributed(
        self, Name: str, ItemType: int = 0
    ) -> tuple[int, list[str], list[str], list[int], list[int], list[int], list[float], list[float], list[float], list[float], list[float], int]:
        """
        Cargas distribuidas en el frame.
        Retorna: (n, FrameName[], LoadPat[], MyType[], Dir[], RelAbsType[], Dist1[], Dist2[], Val1[], Val2[], CSys[], retval)
        """
        ...

    def GetLoadPoint(
        self, Name: str, ItemType: int = 0
    ) -> tuple[int, list[str], list[str], list[int], list[int], list[float], list[float], int]:
        """
        Cargas puntuales en el frame.
        Retorna: (n, FrameName[], LoadPat[], MyType[], Dir[], Dist[], Val[], retval)
        """
        ...

    def GetMass(self, Name: str) -> tuple[float, int]:
        """Masa adicional por unidad de longitud. Retorna: (MassPerLen, retval)"""
        ...

    def GetMatTemp(self, Name: str) -> tuple[float, str, int]:
        """Retorna: (Temp, PatternName, retval)"""
        ...

    def GetPDeltaForce(self, Name: str) -> tuple[int, list[float], list[int], int]:
        """Retorna: (n, PDeltaForce[], Dir[], retval)"""
        ...

    def GetTCLimits(self, Name: str) -> tuple[bool, float, bool, float, int]:
        """Límites de tensión/compresión. Retorna: (LimitCompressionExists, LimitCompression, LimitTensionExists, LimitTension, retval)"""
        ...

    def GetSelected(self, Name: str) -> tuple[bool, int]:
        """Retorna: (Selected, retval)"""
        ...

    def GetLabelFromName(self, Name: str) -> tuple[str, str, int]:
        """Retorna: (Label, Story, retval)"""
        ...

    def GetNameFromLabel(self, Label: str, Story: str) -> tuple[str, int]:
        """Retorna: (Name, retval)"""
        ...

    def GetGroupAssign(self, Name: str) -> tuple[int, list[str], int]:
        """
        Grupos a los que pertenece el frame.
        Retorna: (NumberGroups, GroupName[], retval)
        """
        ...

    def GetPier(self, Name: str) -> tuple[str, int]:
        """Retorna: (PierLabel, retval)"""
        ...

    def GetSpandrel(self, Name: str) -> tuple[str, int]:
        """Retorna: (SpandrelLabel, retval)"""
        ...

    def Count(self) -> int:
        """Número total de frames."""
        ...


class AreaObjInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todos los elementos área del modelo.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetPoints(self, Name: str) -> tuple[int, list[str], int]:
        """
        Joints del contorno del área.
        Retorna: (NumberPoints, PointName[], retval)
        """
        ...

    def GetProperty(self, Name: str) -> tuple[str, int]:
        """
        Propiedad de sección asignada.
        Retorna: (PropName, retval)
        """
        ...

    def GetLocalAxes(self, Name: str) -> tuple[float, bool, int]:
        """Retorna: (Ang, Advanced, retval)"""
        ...

    def GetModifiers(self, Name: str) -> tuple[list[float], int]:
        """
        Modificadores de propiedades (10 valores).
        Retorna: ([f11,f22,f12,m11,m22,m12,v13,v23,MassModifier,WeightModifier], retval)
        """
        ...

    def GetLoadSurface(
        self, Name: str, ItemType: int = 0
    ) -> tuple[int, list[str], list[str], list[int], list[int], list[float], int]:
        """Retorna: (n, AreaName[], LoadPat[], MyType[], Dir[], Val[], retval)"""
        ...

    def GetLoadUniform(
        self, Name: str, ItemType: int = 0
    ) -> tuple[int, list[str], list[str], list[int], list[float], int]:
        """Retorna: (n, AreaName[], LoadPat[], Dir[], Val[], retval)"""
        ...

    def GetMass(self, Name: str) -> tuple[float, int]:
        """Masa adicional por unidad de área. Retorna: (MassPerArea, retval)"""
        ...

    def GetSelected(self, Name: str) -> tuple[bool, int]:
        """Retorna: (Selected, retval)"""
        ...

    def GetGroupAssign(self, Name: str) -> tuple[int, list[str], int]:
        """Retorna: (NumberGroups, GroupName[], retval)"""
        ...

    def Count(self) -> int:
        """Número total de elementos área."""
        ...


class PropMaterialInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todos los materiales del modelo.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetMaterial(self, Name: str) -> tuple[int, int, int, int, int]:
        """
        Tipo y datos del material.
        Retorna: (MyType, SymType, TempDep, Color, retval)
        MyType: 1=Steel, 2=Concrete, 3=NoDesign, 4=Aluminum, 5=ColdFormed, 6=Rebar, 7=Tendon
        SymType: 1=Isotropic, 2=Orthotropic, 3=Anisotropic, 4=Uniaxial
        """
        ...

    def GetMPIsotropic(self, Name: str) -> tuple[float, float, float, float, int]:
        """
        Propiedades mecánicas isotrópicas.
        Retorna: (E, U, A, G, retval)
        E=módulo elasticidad, U=poisson, A=coef. expansión térmica, G=módulo cortante.
        """
        ...

    def GetMPOrthotropic(self, Name: str) -> tuple[list[float], list[float], list[float], int]:
        """
        Propiedades ortotropicas.
        Retorna: (E[3], U[3], A[3], retval)
        """
        ...

    def GetWeightAndMass(self, Name: str) -> tuple[float, float, int]:
        """
        Peso y masa unitaria.
        Retorna: (W, M, retval)  — peso por unidad de volumen, masa por unidad de volumen.
        """
        ...

    def GetOSteel(self, Name: str) -> tuple[float, float, float, float, float, int]:
        """
        Propiedades de diseño de acero.
        Retorna: (Fy, Fu, EFy, EFu, SSType, retval)
        Fy=fluencia, Fu=última, EFy/EFu=esperado.
        SSType: 1=UserDefined, 2=Parametric
        """
        ...

    def GetOConcrete(self, Name: str) -> tuple[float, float, bool, float, int, int]:
        """
        Propiedades de diseño de concreto.
        Retorna: (Fc, IsLightweight, FcsFactor, SSType, SSHysType, retval)
        Fc=resistencia a compresión.
        """
        ...

    def GetOConcrete_1(self, Name: str) -> tuple[float, bool, float, int, int, float, float, float, float, int]:
        """Versión extendida con curva esfuerzo-deformación parametrizada."""
        ...

    def Count(self) -> int:
        """Número total de materiales."""
        ...


class PropFrameInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todas las secciones frame del modelo.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetRectangle(self, Name: str) -> tuple[str, str, float, float, float, float, float, float, float, float, int]:
        """
        Sección rectangular.
        Retorna: (FileName, MatProp, T3, T2, tf, tw, t2b, tfb, Color, Notes, retval)
        T3=peralte (depth), T2=ancho (width).
        retval ≠ 0 si la sección no es rectangular.
        """
        ...

    def GetCircle(self, Name: str) -> tuple[str, str, float, float, float, int]:
        """
        Sección circular.
        Retorna: (FileName, MatProp, T3, Color, Notes, retval)
        T3=diámetro.
        """
        ...

    def GetISection(self, Name: str) -> tuple[str, str, float, float, float, float, float, float, float, float, int]:
        """
        Sección I estándar.
        Retorna: (FileName, MatProp, T3, T2, tf, tw, t2b, tfb, Color, Notes, retval)
        T3=peralte total, T2=ala superior bf, tf=espesor ala, tw=espesor alma.
        """
        ...

    def GetAngle(self, Name: str) -> tuple[str, str, float, float, float, float, float, float, int]:
        """
        Sección ángulo (L).
        Retorna: (FileName, MatProp, T3, T2, tf, tw, Color, Notes, retval)
        """
        ...

    def GetChannel(self, Name: str) -> tuple[str, str, float, float, float, float, float, float, int]:
        """
        Sección canal (C).
        Retorna: (FileName, MatProp, T3, T2, tf, tw, Color, Notes, retval)
        """
        ...

    def GetTee(self, Name: str) -> tuple[str, str, float, float, float, float, float, float, int]:
        """
        Sección T.
        Retorna: (FileName, MatProp, T3, T2, tf, tw, Color, Notes, retval)
        """
        ...

    def GetBox(self, Name: str) -> tuple[str, str, float, float, float, float, float, float, int]:
        """
        Sección caja rectangular (HSS rectangular).
        Retorna: (FileName, MatProp, T3, T2, tf, tw, t2b, tfb, retval)
        """
        ...

    def GetPipe(self, Name: str) -> tuple[str, str, float, float, float, float, int]:
        """
        Sección tubular circular (HSS circular / Pipe).
        Retorna: (FileName, MatProp, T3, tw, Color, Notes, retval)
        T3=diámetro exterior, tw=espesor.
        """
        ...

    def GetSD(self, Name: str) -> tuple[str, str, int]:
        """
        Sección de diseñador (Section Designer).
        Retorna: (FileName, MatProp, retval)
        """
        ...

    def GetRebarBeam(self, Name: str) -> tuple[float, float, float, float, float, float, float, int]:
        """
        Refuerzo de viga de concreto.
        Retorna: (TopCover, BotCover, TopLeftArea, TopRightArea, BotLeftArea, BotRightArea, LateralSpacing, retval)
        """
        ...

    def GetRebarColumn(self, Name: str) -> tuple[int, int, float, float, int, float, float, float, float, float, float, float, float, int]:
        """
        Refuerzo de columna de concreto.
        Retorna: (OverWrite, RebarConfig, LatConfig, ConfineType, NumBars3Dir, Cover, BarSize, ..., retval)
        """
        ...

    def GetModifiers(self, Name: str) -> tuple[list[float], int]:
        """
        Modificadores de propiedades de la sección (8 valores).
        Retorna: ([AxialArea,ShearV2,ShearV3,Torsion,BendingM2,BendingM3,MassModifier,WeightModifier], retval)
        """
        ...

    def GetPropertyType(self, Name: str) -> tuple[int, int]:
        """
        Tipo de sección frame.
        Retorna: (PropType, retval)
        PropType: 1=I/Wide Flange, 2=Channel, 3=T, 4=Angle, 5=DblAngle, 6=Box/Tube,
                  7=Pipe, 8=Rectangular, 9=Circle, 10=General, 11=DbChannel, 15=SD
        """
        ...

    def Count(self) -> int:
        """Número total de secciones frame."""
        ...


class PropAreaInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todas las secciones área.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetSlab(self, Name: str) -> tuple[str, str, int, float, float, float, float, int]:
        """
        Propiedad de losa.
        Retorna: (FileName, MatProp, Type, ThickPlate, ThickMembrane, Color, Notes, retval)
        Type: 1=Slab, 2=Drop, 3=Stiff, 4=Ribbed, 5=Waffle, 6=Mat, 7=Footing
        retval ≠ 0 si no es losa.
        """
        ...

    def GetWall(self, Name: str) -> tuple[str, str, int, float, float, float, int]:
        """
        Propiedad de muro.
        Retorna: (FileName, MatProp, Type, Thickness, Color, Notes, retval)
        Type: 1=Specified, 2=AutoSelectList
        retval ≠ 0 si no es muro.
        """
        ...

    def GetDeck(self, Name: str) -> tuple[str, str, int, float, float, float, float, float, float, float, int]:
        """
        Propiedad de deck metálico.
        Retorna: (FileName, MatProp, DeckType, DrapeThick, RibDepth, RibWidthTop, RibWidthBot, RibSpacing, ShearStudDia, ShearStudHt, retval)
        """
        ...

    def GetPlank(self, Name: str) -> tuple[str, str, float, float, float, int]:
        """
        Propiedad de plank.
        Retorna: (FileName, MatProp, Thickness, Color, Notes, retval)
        """
        ...

    def GetModifiers(self, Name: str) -> tuple[list[float], int]:
        """
        Modificadores de propiedades (10 valores).
        Retorna: ([f11,f22,f12,m11,m22,m12,v13,v23,MassModifier,WeightModifier], retval)
        """
        ...

    def Count(self) -> int:
        """Número total de secciones área."""
        ...


class LoadPatternsInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todos los patrones de carga.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetLoadType(self, Name: str) -> tuple[int, int]:
        """
        Tipo del patrón de carga.
        Retorna: (MyType, retval)
        MyType: 1=Dead, 2=SuperDead, 3=Live, 4=ReduceLive, 5=Quake, 6=Wind,
                7=Snow, 8=Other, 11=Temperature, 25=Other
        """
        ...

    def GetSelfWtMultiplier(self, Name: str) -> tuple[float, int]:
        """
        Multiplicador de peso propio.
        Retorna: (SelfWtMult, retval)
        1.0 = incluye peso propio completo del patrón.
        """
        ...

    def Add(self, Name: str, MyType: int, SelfWTMultiplier: float = 0.0, AddLoadCase: bool = True) -> int:
        """Crea un nuevo patrón de carga. Retorna retval (0=éxito)."""
        ...

    def Delete(self, Name: str) -> int:
        """Elimina un patrón de carga. Retorna retval."""
        ...

    def Count(self) -> int:
        """Número total de patrones de carga."""
        ...


class StaticLinearCasesInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista casos estáticos lineales.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetLoads(self, Name: str) -> tuple[int, list[str], list[float], int]:
        """
        Cargas aplicadas en el caso.
        Retorna: (n, LoadType[], LoadName[], ScaleFactor[], retval)
        LoadType[i]: "Load" (patrón) o "Accel" (aceleración).
        """
        ...


class StaticNonlinearCasesInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """Retorna: (NumberNames, Name[], retval)"""
        ...


class ModalCasesInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista casos modales.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetParameters(self, Name: str) -> tuple[int, int, int, int]:
        """
        Parámetros del caso modal.
        Retorna: (EigenType, MaxModes, MinModes, retval)
        EigenType: 1=Eigen, 2=Ritz
        """
        ...


class ResponseSpectrumCasesInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """Retorna: (NumberNames, Name[], retval)"""
        ...


class LinModalCasesInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """Casos de historial de tiempo lineal modal. Retorna: (NumberNames, Name[], retval)"""
        ...


class NonlinearDirectIntegrationCasesInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """Retorna: (NumberNames, Name[], retval)"""
        ...


class BucklingCasesInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """Retorna: (NumberNames, Name[], retval)"""
        ...


class LoadCasesInterface(Protocol):
    StaticLinear: StaticLinearCasesInterface
    StaticNonlinear: StaticNonlinearCasesInterface
    Modal: ModalCasesInterface
    ResponseSpectrum: ResponseSpectrumCasesInterface
    LinModal: LinModalCasesInterface
    NonlinearDirectIntegration: NonlinearDirectIntegrationCasesInterface
    Buckling: BucklingCasesInterface

    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todos los casos de carga del modelo.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetTypeCode_1(self, Name: str) -> tuple[int, int]:
        """
        Código de tipo del caso.
        Retorna: (CaseType, retval)
        CaseType: 1=LinStatic, 2=NonlinStatic, 3=Modal, 4=RespSpec,
                  5=LinModHistAbs, 7=LinBuckling, 8=Hyperstatic,
                  10=NonlinModHist, 12=LinDirInteg, 13=NonlinDirInteg
        """
        ...

    def Count(self) -> int:
        """Número total de casos de carga."""
        ...


class RespComboInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todas las combinaciones de carga.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetType(self, Name: str) -> tuple[int, int]:
        """
        Tipo de la combinación.
        Retorna: (ComboType, retval)
        ComboType: 0=LinearAdd, 1=Envelope, 2=AbsoluteAdd, 3=SRSS, 4=RangeAdd
        """
        ...

    def GetCaseList(self, Name: str) -> tuple[int, list[str | int], list[str | int], list[float], int]:
        """
        Casos/combos que componen la combinación.
        Retorna: (n, CaseName[], CaseType[], ScaleFactor[], retval)
        Nota: el orden de los campos puede variar por versión de ETABS —
        verificar si CaseName está en índice 1 o 2.
        """
        ...

    def Add(self, Name: str, ComboType: int = 0) -> int:
        """Crea una nueva combinación. Retorna retval."""
        ...

    def Delete(self, Name: str) -> int:
        """Retorna retval."""
        ...

    def Count(self) -> int:
        """Número total de combinaciones."""
        ...


class GroupDefInterface(Protocol):
    def GetNameList(self) -> tuple[int, list[str], int]:
        """
        Lista todos los grupos definidos en el modelo.
        Retorna: (NumberNames, Name[], retval)
        """
        ...

    def GetAssignments(self, Name: str) -> tuple[int, list[int], list[str], int]:
        """
        Elementos asignados al grupo.
        Retorna: (n, ObjectType[], ObjectName[], retval)
        ObjectType: 1=Point, 2=Frame, 3=Cable, 4=Tendon, 5=Area, 6=Solid, 7=Link
        """
        ...

    def Add(self, Name: str) -> int:
        """Crea un nuevo grupo vacío. Retorna retval."""
        ...

    def Clear(self, Name: str) -> int:
        """Vacía el grupo (no lo elimina). Retorna retval."""
        ...

    def Delete(self, Name: str) -> int:
        """Elimina el grupo. Retorna retval."""
        ...

    def Count(self) -> int:
        """Número total de grupos."""
        ...


class ResultsSetupInterface(Protocol):
    def DeselectAllCasesAndCombosForOutput(self) -> int:
        """Deselecciona todos los casos/combos del output. Retorna retval."""
        ...

    def SetCaseSelectedForOutput(self, Name: str, Selected: bool) -> int:
        """Activa/desactiva un caso para output. Retorna retval."""
        ...

    def SetComboSelectedForOutput(self, Name: str, Selected: bool) -> int:
        """Activa/desactiva una combinación para output. Retorna retval."""
        ...

    def GetCaseSelectedForOutput(self, Name: str) -> tuple[bool, int]:
        """Retorna: (Selected, retval)"""
        ...

    def GetComboSelectedForOutput(self, Name: str) -> tuple[bool, int]:
        """Retorna: (Selected, retval)"""
        ...

    def SetOptionDirectHistory(self, Value: int) -> int:
        """
        Opción de output para historial de tiempo directo.
        Value: 1=Envelopes, 2=StepByStep, 3=LastStep
        """
        ...


class ResultsInterface(Protocol):
    Setup: ResultsSetupInterface

    def FrameForce(self, Name: str, ItemType: int = 0) -> tuple[
        int, list[str], list[float], list[str], list[float],
        list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float], list[float],
        int,
    ]:
        """
        Fuerzas internas en elementos frame.
        ItemType: 0=Object, 1=Group, 2=SelectedObjects
        Retorna: (n, Obj[], ObjSta[], Elm[], ElmSta[], LoadCase[], StepType[], StepNum[],
                  P[], V2[], V3[], T[], M2[], M3[], retval)
        P=axial, V2/V3=cortante, T=torsión, M2/M3=momento.
        """
        ...

    def JointReact(self, Name: str, ItemType: int = 0) -> tuple[
        int, list[str], list[str], list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float], list[float],
        int,
    ]:
        """
        Reacciones en joints de apoyo.
        Retorna: (n, Obj[], Elm[], LoadCase[], StepType[], StepNum[],
                  F1[], F2[], F3[], M1[], M2[], M3[], retval)
        """
        ...

    def JointDispl(self, Name: str, ItemType: int = 0) -> tuple[
        int, list[str], list[str], list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float], list[float],
        int,
    ]:
        """
        Desplazamientos de joints.
        Retorna: (n, Obj[], Elm[], LoadCase[], StepType[], StepNum[],
                  U1[], U2[], U3[], R1[], R2[], R3[], retval)
        """
        ...

    def JointVel(self, Name: str, ItemType: int = 0) -> tuple[
        int, list[str], list[str], list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float], list[float],
        int,
    ]:
        """Velocidades de joints (historial de tiempo). Misma forma que JointDispl."""
        ...

    def JointAcc(self, Name: str, ItemType: int = 0) -> tuple[
        int, list[str], list[str], list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float], list[float],
        int,
    ]:
        """Aceleraciones de joints (historial de tiempo). Misma forma que JointDispl."""
        ...

    def BaseReact(self) -> tuple[
        int, list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float], list[float],
        list[float], list[float], list[float],
        int,
    ]:
        """
        Reacción basal global.
        Retorna: (n, LoadCase[], StepType[], StepNum[],
                  FX[], FY[], FZ[], MX[], MY[], MZ[], GX[], GY[], GZ[], retval)
        GX/GY/GZ = centroide de la resultante.
        """
        ...

    def ModalPeriod(self) -> tuple[
        int, list[str], list[str], list[float],
        list[float], list[float], list[float], list[float],
        int,
    ]:
        """
        Periodos y frecuencias modales.
        Retorna: (n, LoadCase[], StepType[], StepNum[],
                  Period[], Frequency[], CircFreq[], EigenValue[], retval)
        """
        ...

    def ModalParticipMassRatio(self) -> tuple[
        int, list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float],
        list[float], list[float], list[float], list[float],
        int,
    ]:
        """
        Razones de masa participante modal.
        Retorna: (n, LoadCase[], StepType[], StepNum[],
                  Period[], UX[], UY[], UZ[], SumUX[], SumUY[], SumUZ[],
                  RX[], RY[], RZ[], SumRX[], SumRY[], SumRZ[], retval)
        """
        ...

    def ModalParticipFact(self) -> tuple[
        int, list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float], list[float],
        int,
    ]:
        """
        Factores de participación modal.
        Retorna: (n, LoadCase[], StepType[], StepNum[],
                  Period[], Ux[], Uy[], Uz[], Rx[], Ry[], Rz[], retval)
        """
        ...

    def StoryDrift(self, Story: str, ItemType: int = 0) -> tuple[
        int, list[str], list[str], list[str], list[float], list[str], list[float],
        list[str], list[float], list[float], list[float],
        int,
    ]:
        """
        Derivas de entrepiso.
        Retorna: (n, Story[], LoadCase[], StepType[], StepNum[],
                  Direction[], Drift[], Label[], X[], Y[], Z[], retval)
        Direction: "X" o "Y"
        """
        ...

    def AreaForceShell(self, Name: str, ItemType: int = 0) -> tuple[
        int, list[str], list[str], list[str], list[str], list[float],
        list[float], list[float], list[float], list[float], list[float],
        list[float], list[float], list[float], list[float],
        int,
    ]:
        """
        Fuerzas de membrana y placa en elementos área.
        Retorna: (n, Obj[], PointName[], LoadCase[], StepType[], StepNum[],
                  F11[], F22[], F12[], FMax[], FMin[], FAngle[],
                  M11[], M22[], M12[], MMax[], MMin[], MAngle[],
                  V13[], V23[], VMax[], VAngle[], retval)
        """
        ...

    def AreaStressShell(self, Name: str, ItemType: int = 0) -> tuple[
        int, list[str], list[str], list[str], list[str], list[float],
        list[float], list[float], list[float],
        int,
    ]:
        """
        Tensiones en elementos área.
        Retorna: (n, Obj[], PointName[], LoadCase[], StepType[], StepNum[],
                  S11Top[], S22Top[], S12Top[], SMaxTop[], SMinTop[], SAngleTop[],
                  S11Bot[], S22Bot[], S12Bot[], SMaxBot[], SMinBot[], SAngleBot[],
                  SVM[], retval)
        """
        ...


class DesignConcreteInterface(Protocol):
    def GetResultsBeam(self, Name: str) -> tuple[
        int, list[str], list[float], list[float], list[float], list[float], int
    ]:
        """
        Resultados de diseño de viga de concreto.
        Requiere haber corrido Design > Run Design > Concrete Frame.
        Retorna: (n, Name[], Station[], LongBot[], LongTop[], Shear[], retval)
        LongBot/LongTop = área de acero longitudinal (mm² o in² según unidades).
        Shear = relación Av/s de refuerzo transversal.
        retval ≠ 0 o n=0 si el frame no es viga o no tiene resultados.
        """
        ...

    def GetResultsColumn(self, Name: str) -> tuple[
        int, list[str], list[float],
        list[str], list[float],
        list[str], list[float],
        list[str], list[float],
        list[str], list[str],
        int,
    ]:
        """
        Resultados de diseño de columna de concreto.
        Retorna: (n, Name[], Station[],
                  PMMCombo[], PMMArea[],
                  VMajorCombo[], AVMajor[],
                  VMinorCombo[], AVMinor[],
                  ErrorSummary[], WarningSummary[], retval)
        PMMArea = área de acero para PMM (axial+flexión biaxial).
        retval ≠ 0 o n=0 si el frame no es columna o no tiene resultados.
        """
        ...

    def GetCode(self) -> tuple[str, int]:
        """
        Código de diseño de concreto activo.
        Retorna: (CodeName, retval)
        Ej: "ACI 318-19", "ACI 318-14", "NTC-RCDF-17"
        """
        ...

    def SetCode(self, CodeName: str) -> int:
        """Establece el código de diseño. Retorna retval."""
        ...

    def StartDesign(self) -> int:
        """
        Corre el diseño de concreto para todos los frames aplicables.
        Retorna retval (0=éxito).
        Equivalente a Design > Run Design > Concrete Frame en la GUI.
        """
        ...

    def ResetDesignResults(self) -> int:
        """Borra todos los resultados de diseño de concreto. Retorna retval."""
        ...

    def DeleteResults(self, Name: str, All: bool = False) -> int:
        """Borra resultados de un frame específico (o todos si All=True). Retorna retval."""
        ...

    def GetOverwrite(self, Name: str, Item: int) -> tuple[float, int]:
        """
        Valor de un overwrite de diseño para un frame.
        Retorna: (Value, retval)
        Item: índice del parámetro a consultar (ver OAPI Reference).
        """
        ...

    def SetOverwrite(self, Name: str, Item: int, Value: float) -> int:
        """Establece un overwrite de diseño. Retorna retval."""
        ...

    def GetPreference(self, Item: int) -> tuple[float, int]:
        """
        Preferencia de diseño de concreto.
        Retorna: (Value, retval)
        """
        ...

    def SetPreference(self, Item: int, Value: float) -> int:
        """Establece una preferencia de diseño. Retorna retval."""
        ...


class DesignSteelInterface(Protocol):
    def GetResultsFrame(self, Name: str) -> tuple[
        int, list[str], list[float],
        list[float], list[str],
        list[float], list[str],
        list[float], list[str],
        list[str], list[str],
        int,
    ]:
        """
        Resultados de diseño de frame de acero.
        Requiere haber corrido Design > Run Design > Steel Frame.
        Retorna: (n, Name[], Station[],
                  TotalDCRatio[], PMMCombo[],
                  VMajorDCRatio[], VMajorCombo[],
                  VMinorDCRatio[], VMinorCombo[],
                  ErrorSummary[], WarningSummary[], retval)
        TotalDCRatio = DCR gobernante (max entre PMM, cortante mayor y menor).
        """
        ...

    def GetCode(self) -> tuple[str, int]:
        """
        Código de diseño de acero activo.
        Retorna: (CodeName, retval)
        Ej: "AISC 360-16", "AISC 360-10", "NTC-AISC-17"
        """
        ...

    def SetCode(self, CodeName: str) -> int:
        """Establece el código de diseño. Retorna retval."""
        ...

    def StartDesign(self) -> int:
        """
        Corre el diseño de acero.
        Equivalente a Design > Run Design > Steel Frame.
        Retorna retval.
        """
        ...

    def ResetDesignResults(self) -> int:
        """Borra todos los resultados de diseño de acero. Retorna retval."""
        ...

    def DeleteResults(self, Name: str, All: bool = False) -> int:
        """Retorna retval."""
        ...

    def GetOverwrite(self, Name: str, Item: int) -> tuple[float, int]:
        """Retorna: (Value, retval)"""
        ...

    def SetOverwrite(self, Name: str, Item: int, Value: float) -> int:
        """Retorna retval."""
        ...

    def GetPreference(self, Item: int) -> tuple[float, int]:
        """Retorna: (Value, retval)"""
        ...

    def SetPreference(self, Item: int, Value: float) -> int:
        """Retorna retval."""
        ...


class FileInterface(Protocol):
    def OpenFile(self, FileName: str) -> int:
        """Abre un modelo ETABS (.edb). Retorna retval."""
        ...

    def Save(self, FileName: str = "") -> int:
        """Guarda el modelo. Sin FileName guarda en la ruta actual. Retorna retval."""
        ...

    def NewBlank(self) -> int:
        """Crea un modelo en blanco. Retorna retval."""
        ...

    def GetCurrentFileName(self) -> tuple[str, int]:
        """Retorna: (FileName, retval)"""
        ...


class AnalyzeInterface(Protocol):
    def RunAnalysis(self) -> int:
        """
        Corre el análisis. Equivalente a Analyze > Run Analysis.
        Retorna retval (0=éxito).
        """
        ...

    def CreateAnalysisModel(self) -> int:
        """Genera el modelo de análisis sin correrlo. Retorna retval."""
        ...

    def SetRunCaseFlag(self, Name: str, Run: bool, All: bool = False) -> int:
        """Activa/desactiva un caso de carga para el análisis. Retorna retval."""
        ...

    def GetRunCaseList(self) -> tuple[int, list[str], list[bool], int]:
        """
        Lista de casos y su estado de activación.
        Retorna: (n, Name[], Run[], retval)
        """
        ...

    def DeleteResults(self, Name: str, All: bool = False) -> int:
        """Elimina resultados del análisis. Retorna retval."""
        ...

    def ModifyUnDeformedGeometry(self, Name: str, SF: float, Stage: int, Original: bool) -> int:
        """Modifica la geometría sin deformar con factores de amplificación. Retorna retval."""
        ...


class SelectInterface(Protocol):
    def All(self, Deselect: bool = False) -> int:
        """Selecciona (o deselecciona) todos los objetos. Retorna retval."""
        ...

    def Group(self, Name: str, Deselect: bool = False) -> int:
        """Selecciona todos los objetos de un grupo. Retorna retval."""
        ...

    def ClearSelection(self) -> int:
        """Limpia toda la selección. Retorna retval."""
        ...

    def GetSelected(self, ItemType: int) -> tuple[int, list[int], list[str], int]:
        """
        Obtiene objetos seleccionados.
        ItemType: 1=Point, 2=Frame, 3=Cable, 4=Tendon, 5=Area, 6=Solid, 7=Link
        Retorna: (n, ObjectType[], ObjectName[], retval)
        """
        ...


class ViewInterface(Protocol):
    def RefreshView(self, Window: int = 0, ZoomLock: bool = False) -> int:
        """Refresca la vista. Window=0 refresca todas. Retorna retval."""
        ...

    def RefreshWindow(self, Window: int = 0) -> int:
        """Retorna retval."""
        ...


# ─────────────────────────────────────────────────────────────────────────────
# SapModel — objeto raíz de la OAPI
# ─────────────────────────────────────────────────────────────────────────────

class SapModel(Protocol):
    """
    Objeto raíz de la ETABS OAPI.

    Se obtiene mediante::

        helper = comtypes.client.CreateObject("ETABSv1.Helper")
        helper = helper.QueryInterface(comtypes.gen.ETABSv1.cHelper)
        etabs  = helper.GetObject("CSI.ETABS.API.ETABSObject")
        sap: SapModel = etabs.SapModel

    Convención de retorno:
        La mayoría de métodos devuelve `retval` como último elemento de la tupla.
        retval == 0  → éxito
        retval != 0  → error
    """

    # ── Sub-objetos ───────────────────────────────────────────────────────────
    Story:         StoryInterface
    PointObj:      PointObjInterface
    FrameObj:      FrameObjInterface
    AreaObj:       AreaObjInterface
    PropMaterial:  PropMaterialInterface
    PropFrame:     PropFrameInterface
    PropArea:      PropAreaInterface
    LoadPatterns:  LoadPatternsInterface
    LoadCases:     LoadCasesInterface
    RespCombo:     RespComboInterface
    GroupDef:      GroupDefInterface
    Results:       ResultsInterface
    DesignConcrete: DesignConcreteInterface
    DesignSteel:   DesignSteelInterface
    File:          FileInterface
    Analyze:       AnalyzeInterface
    Select:        SelectInterface
    View:          ViewInterface

    # ── Métodos raíz ──────────────────────────────────────────────────────────

    def GetModelFilename(self, bIncludePath: bool = True) -> str:
        """
        Ruta completa o nombre del archivo del modelo abierto.
        bIncludePath=False devuelve solo el nombre de archivo sin ruta.
        """
        ...

    def GetPresentUnits(self) -> int:
        """
        Sistema de unidades activo.
        1=lb-in-F  2=lb-ft-F  3=kip-in-F  4=kip-ft-F
        5=kN-mm-C  6=kN-m-C   7=kgf-mm-C  8=kgf-m-C
        9=N-mm-C  10=N-m-C   11=Ton-mm-C 12=Ton-m-C
        13=kN-cm-C 14=kgf-cm-C 15=N-cm-C  16=Ton-cm-C
        """
        ...

    def SetPresentUnits(self, Value: int) -> int:
        """Cambia el sistema de unidades activo. Retorna retval."""
        ...

    def GetPresentUnits_2(self) -> tuple[int, int, int]:
        """
        Unidades activas descompuestas en fuerza, longitud y temperatura.
        Retorna: (ForceUnits, LengthUnits, TempUnits)
        ForceUnits: 1=lb,2=kip,3=kN,4=kgf,5=tonf,6=N
        LengthUnits: 1=in,2=ft,3=mm,4=cm,5=m
        TempUnits:   1=F,2=C
        """
        ...

    def GetVersion(self) -> tuple[str, float, int]:
        """
        Versión del programa.
        Retorna: (ProgramName, Version, retval)
        Ej: ("ETABS", 21.2, 0)
        """
        ...

    def GetDatabaseUnits(self) -> int:
        """
        Sistema de unidades de la base de datos interna (no cambia durante la sesión).
        Mismos códigos que GetPresentUnits.
        """
        ...

    def InitializeNewModel(self, Units: int = 6) -> int:
        """
        Inicializa un nuevo modelo en blanco.
        Units: sistema de unidades (mismos códigos que GetPresentUnits).
        Retorna retval.
        """
        ...

    def Undo(self) -> int:
        """Deshace la última operación. Retorna retval."""
        ...

    def Redo(self) -> int:
        """Rehace la última operación deshecha. Retorna retval."""
        ...

    def LockModel(self, Lock: bool) -> int:
        """
        Bloquea o desbloquea el modelo.
        Lock=True bloquea (necesario para leer resultados de análisis).
        Retorna retval.
        """
        ...

    def GetModelIsLocked(self) -> tuple[bool, int]:
        """Retorna: (IsLocked, retval)"""
        ...

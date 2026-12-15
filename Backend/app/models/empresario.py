from pydantic import BaseModel, Field
from typing import Optional, List, Dict


class EmpresarioBase(BaseModel):
    id: str
    cedula: str
    nombre: str
    empresa: Optional[str] = "Sin Registro de Empresa"
    sector: Optional[str] = "Por Definir"


class EmpresarioResponse(EmpresarioBase):
    tiene_bitacora: bool = False
    archivo_bitacora: Optional[str] = None
    bitacora_file_id: Optional[str] = None


class SincronizacionResponse(BaseModel):
    drive_status: str  # "connected" | "offline" | "api_disabled"
    mensaje: str
    ultima_sincronizacion: str
    total_empresarios: int
    empresarios: List[EmpresarioResponse]


class DiagnosticoItem(BaseModel):
    """Elemento individual de diagnóstico extraído de la bitácora."""
    tipo: str = "info"  # "success" | "warning" | "danger" | "info"
    mensaje: str


class ResumenFinanciero(BaseModel):
    """Cifras financieras principales consolidadas desde la bitácora."""
    ingresos_totales: Optional[float] = None
    costos_fijos: Optional[float] = None
    costos_variables: Optional[float] = None
    saldo_caja: Optional[float] = None
    gastos_personales: Optional[float] = None
    estado_caja: Optional[str] = None


class BitacoraResumenResponse(BaseModel):
    """Respuesta estructurada de la bitácora de un empresario para UI y RAG."""
    empresario_id: str
    archivo_bitacora: Optional[str] = None
    datos_negocio: Dict[str, str] = Field(default_factory=dict)
    finanzas: ResumenFinanciero = Field(default_factory=ResumenFinanciero)
    productos_costeados: List[str] = Field(default_factory=list)
    diagnostico_items: List[DiagnosticoItem] = Field(default_factory=list)
    problematicas: List[str] = Field(default_factory=list)
    resumen_rag: str
    origen: str = "drive"  # "drive" | "cache" | "contingencia"

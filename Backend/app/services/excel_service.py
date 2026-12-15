import io
import re
from typing import List, Dict, Any, Optional
import pandas as pd

# Errores frecuentes de fórmulas en Excel que deben descartarse del contexto RAG
EXCEL_ERROR_TOKENS = {"#DIV/0!", "#VALUE!", "#REF!", "#NAME?", "#N/A", "#NUM!", "#NULL!", "nan", "None"}

# Hojas de guía curricular o catálogo metodológico que no contienen datos del empresario
HOJAS_CURRICULARES_PREFIJOS = (
    "nivel 1",
    "nivel 2",
    "nivel 3",
    "nivel 4",
    "nombres de las asesor",
    "observaciones generales",
)


class ExcelService:
    """Servicio encargado de parsear el listado maestro y las bitácoras de asesoría (.xlsx)."""

    @staticmethod
    def _es_hoja_curricular(nombre_hoja: str) -> bool:
        """Determina si una pestaña corresponde a material guía curricular y no a datos del negocio."""
        normalizado = nombre_hoja.strip().lower()
        return any(normalizado.startswith(prefijo) for prefijo in HOJAS_CURRICULARES_PREFIJOS)

    @staticmethod
    def _limpiar_celda(valor: Any) -> str:
        """Normaliza una celda a texto limpio, descartando NaN y errores de fórmula Excel."""
        if pd.isna(valor):
            return ""
        texto = str(valor).strip()
        if not texto or texto in EXCEL_ERROR_TOKENS:
            return ""
        # Colapsar saltos de línea internos extensos para mantener líneas compactas
        return re.sub(r"\s+", " ", texto)

    @staticmethod
    def _parsear_numero(texto: str) -> Optional[float]:
        """Intenta extraer un valor numérico desde una celda de texto o número."""
        if not texto:
            return None
        limpio = re.sub(r"[^\d.,\-]", "", texto)
        if not limpio or limpio in {"-", ".", ","}:
            return None
        # Si tiene coma y punto, asumir formato estándar o miles
        if "," in limpio and "." in limpio:
            limpio = limpio.replace(",", "")
        elif "," in limpio and len(limpio.split(",")[-1]) == 3:
            limpio = limpio.replace(",", "")
        else:
            limpio = limpio.replace(",", ".")
        try:
            return float(limpio)
        except ValueError:
            return None

    @staticmethod
    def _extraer_valor_en_fila(celdas: List[str], etiqueta_regex: str, preferir_ultimo: bool = False) -> Optional[str]:
        """Busca una etiqueta en una fila compactada y retorna el valor asociado."""
        for idx, celda in enumerate(celdas):
            if re.search(etiqueta_regex, celda, re.IGNORECASE):
                candidatos = celdas[idx + 1:]
                if not candidatos:
                    return None
                return candidatos[-1] if preferir_ultimo else candidatos[0]
        return None

    @staticmethod
    def _extraer_numero_en_fila(celdas: List[str], etiqueta_regex: str) -> Optional[float]:
        """Busca una etiqueta financiera en una fila y retorna el último valor numérico válido."""
        for idx, celda in enumerate(celdas):
            if re.search(etiqueta_regex, celda, re.IGNORECASE):
                numeros = [ExcelService._parsear_numero(c) for c in celdas[idx + 1:]]
                numeros_validos = [n for n in numeros if n is not None]
                if numeros_validos:
                    return numeros_validos[-1]
        return None

    @staticmethod
    def procesar_hoja_emprendedores(contenido_bytes: bytes) -> List[Dict[str, Any]]:
        """
        Procesa el archivo 'Lista Emprendedores.xlsx', leyendo específicamente la hoja 'Emprendedores'.
        Mapea las columnas: ID, Cedula, Nombre, Apellido, Empresa, Sector.
        """
        try:
            df = pd.read_excel(io.BytesIO(contenido_bytes), sheet_name="Emprendedores", engine="openpyxl")
            df.columns = [str(col).strip().lower() for col in df.columns]

            col_id = next((c for c in df.columns if c == "id"), None)
            col_cedula = next((c for c in df.columns if "cedula" in c or "cédula" in c), None)
            col_nombre = next((c for c in df.columns if "nombre" in c), None)
            col_apellido = next((c for c in df.columns if "apellido" in c), None)
            col_empresa = next((c for c in df.columns if "empresa" in c or "negocio" in c), None)
            col_sector = next((c for c in df.columns if "sector" in c or "actividad" in c), None)

            emprendedores = []
            for _, row in df.iterrows():
                raw_cedula = str(row[col_cedula]) if col_cedula and pd.notna(row[col_cedula]) else ""
                match_cedula = re.search(r"\d+", raw_cedula)
                cedula = match_cedula.group() if match_cedula else ""

                if not cedula:
                    continue

                nombre_str = str(row[col_nombre]).strip() if col_nombre and pd.notna(row[col_nombre]) else ""
                apellido_str = str(row[col_apellido]).strip() if col_apellido and pd.notna(row[col_apellido]) else ""
                nombre_completo = f"{nombre_str} {apellido_str}".strip().title()
                id_registro = str(row[col_id]) if col_id and pd.notna(row[col_id]) else cedula

                empresa_val = str(row[col_empresa]).strip() if col_empresa and pd.notna(row[col_empresa]) else "Microempresa Registrada"
                sector_val = str(row[col_sector]).strip() if col_sector and pd.notna(row[col_sector]) else "Por Definir"

                emprendedores.append({
                    "id": id_registro,
                    "cedula": cedula,
                    "nombre": nombre_completo,
                    "empresa": empresa_val,
                    "sector": sector_val,
                })

            return emprendedores

        except Exception as e:
            raise ValueError(f"Error procesando la pestaña 'Emprendedores': {str(e)}")

    @staticmethod
    def extraer_bitacora_estructurada(contenido_bytes: bytes) -> Dict[str, Any]:
        """
        Parsea todas las hojas útiles de una bitácora (.xlsx), filtrando hojas curriculares
        y errores de fórmula, para devolver tanto datos estructurados como un resumen limpio para RAG.
        """
        excel_file = pd.ExcelFile(io.BytesIO(contenido_bytes), engine="openpyxl")
        hojas_totales = excel_file.sheet_names
        hojas_utiles = [h for h in hojas_totales if not ExcelService._es_hoja_curricular(h)]
        if not hojas_utiles:
            hojas_utiles = hojas_totales

        datos_negocio: Dict[str, str] = {}
        finanzas: Dict[str, Any] = {
            "ingresos_totales": None,
            "costos_fijos": None,
            "costos_variables": None,
            "saldo_caja": None,
            "gastos_personales": None,
            "estado_caja": None,
        }
        productos_costeados: List[str] = []
        resumen_partes = [f"Hojas analizadas de la bitácora: {', '.join(hojas_utiles)}."]

        for hoja in hojas_utiles:
            # Se lee con header=None porque las bitácoras WWB tienen bloques paralelos y títulos antes de las tablas
            df = pd.read_excel(excel_file, sheet_name=hoja, header=None)
            if df.empty:
                continue

            filas_limpias: List[str] = []
            en_bloque_gastos_personales = False

            for _, fila in df.iterrows():
                celdas = [ExcelService._limpiar_celda(v) for v in fila.tolist()]
                celdas = [c for c in celdas if c]
                if not celdas:
                    continue

                linea = " | ".join(celdas)
                if "GASTOS PERSONALES QUE EXTRAE DEL NEGOCIO" in linea.upper():
                    en_bloque_gastos_personales = True

                # Extracción de datos generales del negocio
                if not datos_negocio.get("nombre_negocio"):
                    val = ExcelService._extraer_valor_en_fila(celdas, r"^Nombre del Negocio$")
                    if val:
                        datos_negocio["nombre_negocio"] = val
                if not datos_negocio.get("actividad_economica"):
                    val = ExcelService._extraer_valor_en_fila(celdas, r"^Actividad Econ[oó]mica$")
                    if val:
                        datos_negocio["actividad_economica"] = val
                if not datos_negocio.get("redes_sociales"):
                    val = ExcelService._extraer_valor_en_fila(celdas, r"^Redes Sociales")
                    if val:
                        datos_negocio["redes_sociales"] = val
                if not datos_negocio.get("tiempo_inicio"):
                    val = ExcelService._extraer_valor_en_fila(celdas, r"Hace cuanto tiempo inicio")
                    if val:
                        datos_negocio["tiempo_inicio"] = val
                if not datos_negocio.get("expectativa"):
                    val = ExcelService._extraer_valor_en_fila(celdas, r"^Expectativa que tiene")
                    if val:
                        datos_negocio["expectativa"] = val

                # Extracción de métricas financieras clave
                if finanzas["ingresos_totales"] is None and any(re.search(r"^TOTAL INGRESOS$", c, re.IGNORECASE) for c in celdas):
                    finanzas["ingresos_totales"] = ExcelService._extraer_numero_en_fila(celdas, r"^TOTAL INGRESOS$")
                if finanzas["costos_fijos"] is None and any(re.search(r"^TOTAL COSTOS FIJOS$", c, re.IGNORECASE) for c in celdas):
                    finanzas["costos_fijos"] = ExcelService._extraer_numero_en_fila(celdas, r"^TOTAL COSTOS FIJOS$")
                if finanzas["costos_variables"] is None and any(re.search(r"^TOTAL COSTOS VARIABLES$", c, re.IGNORECASE) for c in celdas):
                    finanzas["costos_variables"] = ExcelService._extraer_numero_en_fila(celdas, r"^TOTAL COSTOS VARIABLES$")
                if finanzas["saldo_caja"] is None and any(re.search(r"^SALDO TOTAL EN CAJA$", c, re.IGNORECASE) for c in celdas):
                    finanzas["saldo_caja"] = ExcelService._extraer_numero_en_fila(celdas, r"^SALDO TOTAL EN CAJA$")
                if en_bloque_gastos_personales and any(re.search(r"^TOTAL$", c, re.IGNORECASE) for c in celdas):
                    total_gp = ExcelService._extraer_numero_en_fila(celdas, r"^TOTAL$")
                    if total_gp is not None:
                        finanzas["gastos_personales"] = total_gp
                        en_bloque_gastos_personales = False

                if finanzas["estado_caja"] is None and any(c in {"Positivo", "Negativo"} for c in celdas):
                    finanzas["estado_caja"] = next(c for c in celdas if c in {"Positivo", "Negativo"})

                # Extracción de productos costeados
                prod = ExcelService._extraer_valor_en_fila(celdas, r"(Producto o servicio a costear|Nombre del producto a costear)")
                if prod and prod not in productos_costeados and not prod.lower().startswith("proceso"):
                    productos_costeados.append(prod)

                if len(filas_limpias) < 80:
                    filas_limpias.append(linea)

            if filas_limpias:
                resumen_partes.append(f"\n--- Contenido de la hoja '{hoja}' ---")
                resumen_partes.append("\n".join(filas_limpias))

        diagnostico_items, problematicas = ExcelService._construir_diagnostico(
            datos_negocio=datos_negocio,
            finanzas=finanzas,
            productos_costeados=productos_costeados,
        )

        return {
            "datos_negocio": datos_negocio,
            "finanzas": finanzas,
            "productos_costeados": productos_costeados,
            "diagnostico_items": diagnostico_items,
            "problematicas": problematicas,
            "resumen_rag": "\n".join(resumen_partes),
        }

    @staticmethod
    def _construir_diagnostico(
        datos_negocio: Dict[str, str],
        finanzas: Dict[str, Any],
        productos_costeados: List[str],
    ) -> tuple[List[Dict[str, str]], List[str]]:
        """Genera alertas de diagnóstico y etiquetas de problemáticas a partir de datos reales."""
        diagnostico: List[Dict[str, str]] = []
        problematicas: List[str] = []

        if finanzas.get("costos_fijos") is not None or finanzas.get("costos_variables") is not None:
            diagnostico.append({"tipo": "success", "mensaje": "Estructura de costos registrada en bitácora."})
        else:
            diagnostico.append({"tipo": "warning", "mensaje": "Falta completar la estructura de costos."})
            problematicas.append("Registro de Costos")

        if finanzas.get("saldo_caja") is not None:
            if finanzas["saldo_caja"] > 0:
                diagnostico.append({
                    "tipo": "success",
                    "mensaje": f"Saldo en caja positivo (${finanzas['saldo_caja']:,.0f}).",
                })
            else:
                diagnostico.append({
                    "tipo": "danger",
                    "mensaje": f"Saldo en caja crítico (${finanzas['saldo_caja']:,.0f}).",
                })
                problematicas.append("Flujo de Caja Negativo")

        gastos_pers = finanzas.get("gastos_personales")
        if gastos_pers is not None and gastos_pers > 0:
            diagnostico.append({
                "tipo": "warning",
                "mensaje": f"Extrae gastos personales del negocio (${gastos_pers:,.0f}).",
            })
            problematicas.append("Mezcla de Finanzas Personales")

        redes = (datos_negocio.get("redes_sociales") or "").strip().lower()
        if not redes or "no ten" in redes or redes in {"no", "ninguna", "n/a"}:
            diagnostico.append({"tipo": "danger", "mensaje": "Sin canal digital o redes sociales activas."})
            problematicas.append("Ventas Digitales")

        if productos_costeados:
            diagnostico.append({
                "tipo": "success",
                "mensaje": f"Costeo realizado para: {', '.join(productos_costeados[:3])}.",
            })
        else:
            problematicas.append("Costeo Unitario")

        if not problematicas:
            problematicas.append("Seguimiento Comercial")

        return diagnostico, problematicas

    @staticmethod
    def extraer_resumen_bitacora(contenido_bytes: bytes) -> str:
        """
        Lee una bitácora individual de asesoría (.xlsx) y retorna un resumen textual limpio
        para inyectar en el prompt del LLM.
        """
        try:
            estructurada = ExcelService.extraer_bitacora_estructurada(contenido_bytes)
            return estructurada["resumen_rag"]
        except Exception as e:
            return f"Bitácora presente en Drive pero no se pudo parsear el contenido: {str(e)}"

    @staticmethod
    def generar_contexto_contingencia(nombre: str, empresa: str, sector: str) -> str:
        """
        Genera un contexto representativo de diagnóstico para microempresarios
        cuando la bitácora no se puede descargar o no está vinculada.
        """
        return f"""
- Estado General: Expediente activo en programa de fortalecimiento microempresarial.
- Diagnóstico Inicial:
  * Ventas: Concentradas en canal presencial / "boca a boca". Sin presencia digital estructurada.
  * Finanzas: Registros manuales en cuaderno. Alerta moderada de mezcla de dinero del hogar con compras del negocio.
  * Costos: Conoce el precio de compra de insumos, pero no calcula la mano de obra propia en el costo final.
  * Meta Anterior: Organizar recibos de proveedores y definir precios base.
"""


excel_service = ExcelService()

import time
import re
from datetime import datetime
from typing import Optional, List, Dict
from app.models.empresario import (
    EmpresarioResponse,
    SincronizacionResponse,
    BitacoraResumenResponse,
    DiagnosticoItem,
    ResumenFinanciero,
)
from app.services.drive_service import drive_service
from app.services.excel_service import excel_service
from app.utils.constants import FOLDER_ASESORIAS_NAME, FOLDER_ASESORIAS_2026_NAME, FILE_LISTA_EMPRENDEDORES_NAME

# Lista de contingencia basada en los archivos reales de Drive
EMPRESARIOS_CONTINGENCIA = [
    {
        "id": "80442045",
        "cedula": "80442045",
        "nombre": "Raúl Hernán Ortiz Beltrán",
        "empresa": "Muebles Ortiz",
        "sector": "Madera y Muebles",
        "tiene_bitacora": True,
        "archivo_bitacora": "Bitacora 80442045 RAUL HERNAN ORTIZ BELTRAN.xlsx",
        "bitacora_file_id": "mock-drive-id-80442045"
    },
    {
        "id": "29740252",
        "cedula": "29740252",
        "nombre": "María Isabel Yepes Ascensio",
        "empresa": "Confecciones El Sol",
        "sector": "Textil y Confección",
        "tiene_bitacora": True,
        "archivo_bitacora": "Bitacora 29740252 MARIA ISABEL YEPES ASCENSIO.xlsx",
        "bitacora_file_id": "mock-drive-id-29740252"
    },
    {
        "id": "1007706965",
        "cedula": "1007706965",
        "nombre": "Stefanny Bernal Benavides",
        "empresa": "Detalles Stefanny",
        "sector": "Artesanías y Regalos",
        "tiene_bitacora": True,
        "archivo_bitacora": "Bitacora 1007706965 STEFANNY BERNAL BENAVIDES.xlsx",
        "bitacora_file_id": "mock-drive-id-1007706965"
    },
    {
        "id": "31880769",
        "cedula": "31880769",
        "nombre": "Luz Eugenia Pérez Peña",
        "empresa": "Comercializadora Pérez",
        "sector": "Comercio Minorista",
        "tiene_bitacora": True,
        "archivo_bitacora": "Bitacora 31880769 LUZ EUGENIA PEREZ PEÑA.xlsx",
        "bitacora_file_id": "mock-drive-id-31880769"
    },
    {
        "id": "1061777035",
        "cedula": "1061777035",
        "nombre": "Astrid Natalia Aranda Patiño",
        "empresa": "Estética Natalia",
        "sector": "Servicios y Belleza",
        "tiene_bitacora": True,
        "archivo_bitacora": "Bitacora 1061777035 ASTRID NATALIA ARANDA PATIÑO.xlsx",
        "bitacora_file_id": "mock-drive-id-1061777035"
    }
]

class DataPipelineService:
    CACHE_TTL_SEGUNDOS = 600  # 10 minutos de caché en memoria

    def __init__(self):
        self._cache_data: Optional[List[EmpresarioResponse]] = None
        self._cache_timestamp: float = 0.0
        self._drive_status: str = "disconnected"
        self._mensaje_status: str = "Inicializando pipeline de datos..."
        self._ultima_sync: str = "Nunca"
        # Caché en memoria de bitácoras parseadas indexada por bitacora_file_id
        self._bitacora_cache: Dict[str, tuple[float, BitacoraResumenResponse]] = {}

    def _es_cache_valida(self) -> bool:
        if self._cache_data is None:
            return False
        return (time.time() - self._cache_timestamp) < self.CACHE_TTL_SEGUNDOS

    def obtener_catalogo_empresarios(self, forzar: bool = False) -> SincronizacionResponse:
        """
        Retorna la lista de empresarios utilizando la caché si es válida,
        o consultando Google Drive si ha expirado o si forzar=True.
        """
        if not forzar and self._es_cache_valida():
            return SincronizacionResponse(
                drive_status=self._drive_status,
                mensaje=f"Datos servidos desde caché en memoria (TTL restante: {int(self.CACHE_TTL_SEGUNDOS - (time.time() - self._cache_timestamp))}s)",
                ultima_sincronizacion=self._ultima_sync,
                total_empresarios=len(self._cache_data),
                empresarios=self._cache_data
            )

        if forzar:
            # Al forzar sincronización del catálogo también invalidamos la caché de bitácoras
            self._bitacora_cache.clear()

        # Sincronización real con Google Drive
        try:
            # Paso 1: Buscar carpeta 'Asesorias'
            id_folder_asesorias = drive_service.buscar_id_por_nombre(FOLDER_ASESORIAS_NAME, es_carpeta=True)

            # Paso 2: Descargar 'Lista Emprendedores.xlsx'
            id_excel_lista = drive_service.buscar_id_por_nombre(FILE_LISTA_EMPRENDEDORES_NAME, parent_id=id_folder_asesorias)
            bytes_lista = drive_service.descargar_archivo_bytes(id_excel_lista)
            lista_emprendedores = excel_service.procesar_hoja_emprendedores(bytes_lista)

            # Paso 3: Listar bitácoras en 'Asesorias_2026'
            id_folder_2026 = drive_service.buscar_id_por_nombre(FOLDER_ASESORIAS_2026_NAME, parent_id=id_folder_asesorias, es_carpeta=True)
            archivos_bitacoras = drive_service.listar_archivos_carpeta(id_folder_2026)

            # Paso 4: Cruzar por cédula
            mapa_bitacoras = {}
            for archivo in archivos_bitacoras:
                match = re.search(r'\d+', archivo['name'])
                if match:
                    cedula_num = match.group()
                    mapa_bitacoras[cedula_num] = {
                        "id": archivo['id'],
                        "nombre": archivo['name']
                    }

            resultado: List[EmpresarioResponse] = []
            for emp in lista_emprendedores:
                ced = emp["cedula"]
                tiene = ced in mapa_bitacoras
                info = mapa_bitacoras.get(ced, {})
                resultado.append(EmpresarioResponse(
                    id=emp["id"],
                    cedula=ced,
                    nombre=emp["nombre"],
                    empresa=emp.get("empresa", "Microempresa Registrada"),
                    sector=emp.get("sector", "Por Definir"),
                    tiene_bitacora=tiene,
                    archivo_bitacora=info.get("nombre", None),
                    bitacora_file_id=info.get("id", None)
                ))

            # Actualizar caché
            self._cache_data = resultado
            self._cache_timestamp = time.time()
            self._drive_status = "connected"
            self._ultima_sync = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._mensaje_status = "Sincronizado exitosamente con Google Drive."

        except Exception as e:
            error_str = str(e)
            print(f"⚠️ Aviso en sincronización de Google Drive: {error_str}")

            if "Google Drive API has not been used" in error_str or "accessNotConfigured" in error_str:
                self._drive_status = "api_disabled"
                self._mensaje_status = "Google Drive API pendiente de activación en Google Cloud Console."
            else:
                self._drive_status = "offline"
                self._mensaje_status = f"Modo contingencia: {error_str[:120]}"

            # Si ya teníamos caché previa, la mantenemos
            if self._cache_data is None:
                self._cache_data = [EmpresarioResponse(**item) for item in EMPRESARIOS_CONTINGENCIA]
                self._ultima_sync = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            self._cache_timestamp = time.time()

        return SincronizacionResponse(
            drive_status=self._drive_status,
            mensaje=self._mensaje_status,
            ultima_sincronizacion=self._ultima_sync,
            total_empresarios=len(self._cache_data),
            empresarios=self._cache_data
        )

    def obtener_empresario_por_id(self, id_o_cedula: str) -> Optional[EmpresarioResponse]:
        catalogo = self.obtener_catalogo_empresarios(forzar=False)
        for emp in catalogo.empresarios:
            if emp.id == id_o_cedula or emp.cedula == id_o_cedula:
                return emp
        return None

    def obtener_bitacora_empresario(self, id_o_cedula: str) -> Optional[BitacoraResumenResponse]:
        """
        Retorna el resumen estructurado y texto RAG de la bitácora de un empresario.
        Utiliza caché en memoria por bitacora_file_id (TTL 10 min) para evitar descargas repetidas.
        """
        emp = self.obtener_empresario_por_id(id_o_cedula)
        if not emp:
            return None

        file_id = emp.bitacora_file_id
        if emp.tiene_bitacora and file_id and not file_id.startswith("mock-drive-id-"):
            cached = self._bitacora_cache.get(file_id)
            if cached and (time.time() - cached[0]) < self.CACHE_TTL_SEGUNDOS:
                return cached[1].model_copy(update={"origen": "cache"})

            try:
                bytes_excel = drive_service.descargar_archivo_bytes(file_id)
                estructurada = excel_service.extraer_bitacora_estructurada(bytes_excel)
                respuesta = BitacoraResumenResponse(
                    empresario_id=emp.id,
                    archivo_bitacora=emp.archivo_bitacora,
                    datos_negocio=estructurada["datos_negocio"],
                    finanzas=ResumenFinanciero(**estructurada["finanzas"]),
                    productos_costeados=estructurada["productos_costeados"],
                    diagnostico_items=[DiagnosticoItem(**d) for d in estructurada["diagnostico_items"]],
                    problematicas=estructurada["problematicas"],
                    resumen_rag=estructurada["resumen_rag"],
                    origen="drive",
                )
                self._bitacora_cache[file_id] = (time.time(), respuesta)
                return respuesta
            except Exception as e:
                print(f"⚠️ No se pudo descargar/parsear bitácora '{file_id}': {e}")

        # Fallback estructurado cuando no hay bitácora real o falla la descarga
        resumen_contingencia = excel_service.generar_contexto_contingencia(
            emp.nombre,
            emp.empresa or "Microempresa Registrada",
            emp.sector or "Por Definir",
        )
        return BitacoraResumenResponse(
            empresario_id=emp.id,
            archivo_bitacora=emp.archivo_bitacora,
            datos_negocio={"nombre_negocio": emp.empresa or "Microempresa Registrada"},
            finanzas=ResumenFinanciero(),
            productos_costeados=[],
            diagnostico_items=[
                DiagnosticoItem(tipo="warning", mensaje="Bitácora pendiente de sincronización real desde Drive."),
                DiagnosticoItem(tipo="warning", mensaje="Validar separación de finanzas personales y del negocio."),
                DiagnosticoItem(tipo="danger", mensaje="Confirmar presencia y ventas en canal digital."),
            ],
            problematicas=["Ventas Digitales", "Separación de Finanzas", "Registro de Costos"],
            resumen_rag=resumen_contingencia,
            origen="contingencia",
        )


data_pipeline_service = DataPipelineService()

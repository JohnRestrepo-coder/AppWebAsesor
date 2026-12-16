import unittest
from unittest.mock import patch
from app.services.data_pipeline_service import DataPipelineService, EMPRESARIOS_CONTINGENCIA


class TestDataPipelineService(unittest.TestCase):
    """Pruebas unitarias para el pipeline de sincronización y caché de empresarios."""

    def setUp(self):
        self.pipeline = DataPipelineService()

    @patch("app.services.data_pipeline_service.excel_service")
    @patch("app.services.data_pipeline_service.drive_service")
    def test_sincronizacion_exitosa_y_cache(self, mock_drive, mock_excel):
        """Verifica cruce por cédula desde Drive y reutilización de caché en memoria."""
        mock_drive.buscar_id_por_nombre.side_effect = ["folder-asesorias", "file-lista", "folder-2026"]
        mock_drive.descargar_archivo_bytes.return_value = b"excel-bytes"
        mock_excel.procesar_hoja_emprendedores.return_value = [
            {
                "id": "101",
                "cedula": "80442045",
                "nombre": "Raúl Ortiz",
                "empresa": "Muebles Ortiz",
                "sector": "Madera",
            },
            {
                "id": "102",
                "cedula": "99999999",
                "nombre": "Ana Gómez",
                "empresa": "Panadería Ana",
                "sector": "Alimentos",
            },
        ]
        mock_drive.listar_archivos_carpeta.return_value = [
            {"id": "bit-1", "name": "Bitacora 80442045 RAUL ORTIZ.xlsx"}
        ]

        res = self.pipeline.obtener_catalogo_empresarios(forzar=False)

        self.assertEqual(res.drive_status, "connected")
        self.assertEqual(res.total_empresarios, 2)
        self.assertTrue(res.empresarios[0].tiene_bitacora)
        self.assertEqual(res.empresarios[0].bitacora_file_id, "bit-1")
        self.assertFalse(res.empresarios[1].tiene_bitacora)

        # Segunda llamada sin forzar debe usar caché sin volver a llamar a Drive
        mock_drive.buscar_id_por_nombre.reset_mock()
        res_cache = self.pipeline.obtener_catalogo_empresarios(forzar=False)
        mock_drive.buscar_id_por_nombre.assert_not_called()
        self.assertIn("caché en memoria", res_cache.mensaje)

    @patch("app.services.data_pipeline_service.excel_service")
    @patch("app.services.data_pipeline_service.drive_service")
    def test_forzar_sincronizacion_consulta_drive_nuevamente(self, mock_drive, mock_excel):
        """Verifica que forzar=True invalida la caché y vuelve a consultar Drive."""
        mock_drive.buscar_id_por_nombre.side_effect = [
            "f1", "f2", "f3",
            "f1", "f2", "f3",
        ]
        mock_drive.descargar_archivo_bytes.return_value = b"excel"
        mock_excel.procesar_hoja_emprendedores.return_value = []
        mock_drive.listar_archivos_carpeta.return_value = []

        self.pipeline.obtener_catalogo_empresarios(forzar=False)
        self.pipeline.obtener_catalogo_empresarios(forzar=True)

        self.assertEqual(mock_drive.buscar_id_por_nombre.call_count, 6)

    @patch("app.services.data_pipeline_service.drive_service")
    def test_fallback_api_disabled(self, mock_drive):
        """Verifica detección de API deshabilitada y entrega de lista de contingencia."""
        mock_drive.buscar_id_por_nombre.side_effect = Exception(
            "403 accessNotConfigured: Google Drive API has not been used in project"
        )

        res = self.pipeline.obtener_catalogo_empresarios(forzar=True)

        self.assertEqual(res.drive_status, "api_disabled")
        self.assertEqual(res.total_empresarios, len(EMPRESARIOS_CONTINGENCIA))

    @patch("app.services.data_pipeline_service.drive_service")
    def test_fallback_offline(self, mock_drive):
        """Verifica modo contingencia offline ante errores genéricos de conexión."""
        mock_drive.buscar_id_por_nombre.side_effect = RuntimeError("Timeout de red")

        res = self.pipeline.obtener_catalogo_empresarios(forzar=True)

        self.assertEqual(res.drive_status, "offline")
        self.assertEqual(res.total_empresarios, len(EMPRESARIOS_CONTINGENCIA))

        emp = self.pipeline.obtener_empresario_por_id("80442045")
        self.assertIsNotNone(emp)
        self.assertEqual(emp.cedula, "80442045")
        self.assertIsNone(self.pipeline.obtener_empresario_por_id("inexistente"))

    @patch("app.services.data_pipeline_service.excel_service")
    @patch("app.services.data_pipeline_service.drive_service")
    def test_obtener_bitacora_empresario_y_cache(self, mock_drive, mock_excel):
        """Verifica descarga, parseo estructurado y caché por bitacora_file_id."""
        mock_drive.buscar_id_por_nombre.side_effect = ["f1", "f2", "f3"]
        mock_drive.descargar_archivo_bytes.side_effect = [b"lista", b"bitacora-bytes"]
        mock_excel.procesar_hoja_emprendedores.return_value = [
            {"id": "101", "cedula": "4861038", "nombre": "Jenny Ojeda", "empresa": "Negocio J", "sector": "Comercio"}
        ]
        mock_drive.listar_archivos_carpeta.return_value = [
            {"id": "drive-bit-486", "name": "BITACORA 4861038 JENNY.xlsx"}
        ]
        mock_excel.extraer_bitacora_estructurada.return_value = {
            "datos_negocio": {"nombre_negocio": "Negocio J"},
            "finanzas": {"ingresos_totales": 1500000.0},
            "productos_costeados": ["Arepa"],
            "diagnostico_items": [{"tipo": "success", "mensaje": "OK"}],
            "problematicas": ["Ventas Digitales"],
            "resumen_rag": "Resumen limpio de bitácora",
        }

        bit1 = self.pipeline.obtener_bitacora_empresario("4861038")
        self.assertIsNotNone(bit1)
        self.assertEqual(bit1.origen, "drive")
        self.assertEqual(bit1.finanzas.ingresos_totales, 1500000.0)

        # Segunda llamada debe responder desde caché sin descargar nuevamente
        bit2 = self.pipeline.obtener_bitacora_empresario("4861038")
        self.assertEqual(bit2.origen, "cache")
        self.assertEqual(mock_drive.descargar_archivo_bytes.call_count, 2)

    @patch("app.services.data_pipeline_service.excel_service")
    @patch("app.services.data_pipeline_service.drive_service")
    def test_sincronizacion_con_dx1_y_subcarpetas_por_empresario(self, mock_drive, mock_excel):
        """Verifica resolución de maestro DX1 y bitácoras dentro de subcarpetas excluyendo Plan de Inversión."""
        mock_drive.buscar_id_por_nombre.side_effect = [
            "root-folder",
            FileNotFoundError("No Lista Emprendedores.xlsx"),
            FileNotFoundError("No Asesorias_2026"),
        ]
        mock_drive.listar_subcarpetas.side_effect = [
            [{"id": "carpeta-archivp", "name": "Archivp"}],
            [{"id": "sub-821254", "name": "821254 - YANINA MAIRET BELLO TORRES"}],
        ]
        mock_drive.listar_archivos_carpeta.side_effect = [
            [{"id": "dx1-id", "name": "DX1_Yaru_Virtual_2025_prueba.xlsx"}],
            [],
            [
                {"id": "inv-id", "name": "821254 YANINA MAIRET BELLO TORRES PLAN DE INVERSION.xlsx"},
                {"id": "bit-yanina", "name": "P.P.T. 821254 YANINA MAIRET BELLO TORRES.xlsx"},
            ],
        ]
        mock_drive.descargar_archivo_bytes.return_value = b"dx1-bytes"
        mock_excel.procesar_hoja_emprendedores.return_value = [
            {
                "id": "1",
                "cedula": "821254",
                "nombre": "Yanina Mairet Bello Torres",
                "empresa": "Yanina Modas",
                "sector": "Confección",
            }
        ]

        res = self.pipeline.obtener_catalogo_empresarios(forzar=True)

        self.assertEqual(res.drive_status, "connected")
        self.assertEqual(res.total_empresarios, 1)
        self.assertTrue(res.empresarios[0].tiene_bitacora)
        self.assertEqual(res.empresarios[0].bitacora_file_id, "bit-yanina")
        self.assertEqual(
            res.empresarios[0].archivo_bitacora,
            "P.P.T. 821254 YANINA MAIRET BELLO TORRES.xlsx",
        )


if __name__ == "__main__":
    unittest.main()

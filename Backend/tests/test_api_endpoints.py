import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import app
from app.models.empresario import (
    EmpresarioResponse,
    SincronizacionResponse,
    BitacoraResumenResponse,
    DiagnosticoItem,
    ResumenFinanciero,
)


class TestApiEndpoints(unittest.TestCase):
    """Pruebas de integración de los endpoints FastAPI usando mocks de servicios externos."""

    def setUp(self):
        self.client = TestClient(app)

    def test_root_and_health(self):
        """Verifica que los endpoints generales de estado respondan HTTP 200."""
        res_root = self.client.get("/")
        self.assertEqual(res_root.status_code, 200)
        self.assertEqual(res_root.json()["estado"], "operativo")

        res_health = self.client.get("/health")
        self.assertEqual(res_health.status_code, 200)
        self.assertEqual(res_health.json(), {"status": "ok"})

    @patch("app.api.empresarios.data_pipeline_service")
    def test_listar_y_sincronizar_empresarios(self, mock_pipeline):
        """Verifica GET /api/empresarios y POST /api/empresarios/sincronizar."""
        mock_resp = SincronizacionResponse(
            drive_status="connected",
            mensaje="OK",
            ultima_sincronizacion="2026-12-14 22:00:00",
            total_empresarios=1,
            empresarios=[
                EmpresarioResponse(
                    id="80442045",
                    cedula="80442045",
                    nombre="Raúl Ortiz",
                    empresa="Muebles Ortiz",
                    sector="Madera",
                    tiene_bitacora=True,
                    archivo_bitacora="Bitacora_80442045.xlsx",
                    bitacora_file_id="file-1",
                )
            ],
        )
        mock_pipeline.obtener_catalogo_empresarios.return_value = mock_resp

        res_list = self.client.get("/api/empresarios")
        self.assertEqual(res_list.status_code, 200)
        self.assertEqual(res_list.json()["total_empresarios"], 1)

        res_sync = self.client.post("/api/empresarios/sincronizar")
        self.assertEqual(res_sync.status_code, 200)
        mock_pipeline.obtener_catalogo_empresarios.assert_called_with(forzar=True)

    @patch("app.api.empresarios.data_pipeline_service")
    def test_detalle_empresario_y_404(self, mock_pipeline):
        """Verifica detalle por ID/cédula y respuesta 404 cuando no existe."""
        mock_pipeline.obtener_empresario_por_id.return_value = EmpresarioResponse(
            id="80442045",
            cedula="80442045",
            nombre="Raúl Ortiz",
        )
        res_ok = self.client.get("/api/empresarios/80442045")
        self.assertEqual(res_ok.status_code, 200)
        self.assertEqual(res_ok.json()["nombre"], "Raúl Ortiz")

        mock_pipeline.obtener_empresario_por_id.return_value = None
        res_404 = self.client.get("/api/empresarios/000000")
        self.assertEqual(res_404.status_code, 404)

    @patch("app.api.empresarios.data_pipeline_service")
    def test_obtener_bitacora_empresario(self, mock_pipeline):
        """Verifica GET /api/empresarios/{id}/bitacora con datos estructurados."""
        mock_pipeline.obtener_bitacora_empresario.return_value = BitacoraResumenResponse(
            empresario_id="80442045",
            archivo_bitacora="Bitacora_80442045.xlsx",
            datos_negocio={"nombre_negocio": "Muebles Ortiz"},
            finanzas=ResumenFinanciero(ingresos_totales=2500000.0, saldo_caja=1820000.0),
            productos_costeados=["Estante"],
            diagnostico_items=[DiagnosticoItem(tipo="success", mensaje="Saldo en caja positivo")],
            problematicas=["Ventas Digitales"],
            resumen_rag="Resumen bitácora",
            origen="drive",
        )

        res = self.client.get("/api/empresarios/80442045/bitacora")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["finanzas"]["ingresos_totales"], 2500000.0)
        self.assertEqual(res.json()["problematicas"], ["Ventas Digitales"])

    @patch("app.api.ia.gemini_service")
    @patch("app.api.ia.data_pipeline_service")
    def test_consulta_ia_con_bitacora_mock(self, mock_pipeline, mock_gemini):
        """Verifica orquestación RAG en POST /api/consulta-ia usando caché de bitácoras."""
        mock_pipeline.obtener_empresario_por_id.return_value = EmpresarioResponse(
            id="80442045",
            cedula="80442045",
            nombre="Raúl Ortiz",
            empresa="Muebles Ortiz",
            sector="Madera",
            tiene_bitacora=True,
            archivo_bitacora="Bitacora_80442045.xlsx",
            bitacora_file_id="drive-file-123",
        )
        mock_pipeline.obtener_bitacora_empresario.return_value = BitacoraResumenResponse(
            empresario_id="80442045",
            archivo_bitacora="Bitacora_80442045.xlsx",
            resumen_rag="Ventas mensuales: $2.500.000",
            origen="cache",
        )
        mock_gemini.consultar = AsyncMock(return_value="Recomendación estratégica WWB")
        mock_gemini.active_model_name = "gemini-2.5-flash"

        res = self.client.post(
            "/api/consulta-ia",
            json={
                "empresario_id": "80442045",
                "pregunta": "¿Cómo mejorar las ventas?",
                "tipo_analisis": "ventas",
            },
        )

        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["tipo_analisis"], "ventas")
        self.assertEqual(data["respuesta"], "Recomendación estratégica WWB")
        self.assertIn("Bitacora_80442045.xlsx", data["contexto_utilizado"])


if __name__ == "__main__":
    unittest.main()

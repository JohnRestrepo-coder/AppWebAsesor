import unittest
import io
import pandas as pd
from app.services.excel_service import ExcelService


class TestExcelService(unittest.TestCase):
    """Pruebas unitarias para el parseo de hojas de emprendedores y bitácoras."""

    def test_generar_contexto_contingencia(self):
        contexto = ExcelService.generar_contexto_contingencia(
            nombre="Stefanny Bernal",
            empresa="Detalles Stefanny",
            sector="Artesanías",
        )
        self.assertIn("Diagnóstico Inicial", contexto)
        self.assertIn("Ventas", contexto)
        self.assertIn("Finanzas", contexto)

    def test_extraer_resumen_bitacora_dummy_excel(self):
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df_diagnostico = pd.DataFrame({
                "Concepto": ["Costos", "Ventas", "Separación de Dinero"],
                "Estado": ["Pendiente", "Regular", "Requiere acompañamiento"],
            })
            df_diagnostico.to_excel(writer, sheet_name="Diagnóstico", index=False)
        output.seek(0)

        resumen = ExcelService.extraer_resumen_bitacora(output.getvalue())
        self.assertIn("Diagnóstico", resumen)
        self.assertIn("Costos", resumen)

    def test_extraer_bitacora_estructurada_filtra_ruido_y_extrae_finanzas(self):
        """Simula estructura real WWB: bloques paralelos, #DIV/0! y hoja curricular NIVEL 1."""
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            filas_asesoria_1 = [
                ["ASESORIA 1: Ordeno mis cuentas", None, None, None],
                ["Datos del negocio", None, None, None],
                ["Nombre del Negocio", "La bendicion de Dios", None, None],
                ["Actividad Económica", "Venta comida rapida", None, None],
                ["Redes Sociales (Link)", "No tenemos", None, None],
                ["INGRESOS", "TOTAL INGRESOS", 2500000, None],
                ["COSTOS FIJOS", "TOTAL COSTOS FIJOS", 280000, None],
                ["COSTOS VARIABLES", "TOTAL COSTOS VARIABLES", 400000, None],
                ["Flujo", "SALDO TOTAL EN CAJA", 1820000, "Positivo"],
                ["GASTOS PERSONALES QUE EXTRAE DEL NEGOCIO", None, None, None],
                ["TOTAL", 300000, None, None],
                ["Producto o servicio a costear:", "Empanada", "#DIV/0!", None],
            ]
            pd.DataFrame(filas_asesoria_1).to_excel(
                writer, sheet_name="Asesoria 1", index=False, header=False
            )
            pd.DataFrame([["Sesión", "Líder"], [0, "Jully"]]).to_excel(
                writer, sheet_name="NIVEL 1 - Me organizo", index=False, header=False
            )
        output.seek(0)

        resultado = ExcelService.extraer_bitacora_estructurada(output.getvalue())

        self.assertEqual(resultado["datos_negocio"]["nombre_negocio"], "La bendicion de Dios")
        self.assertEqual(resultado["datos_negocio"]["redes_sociales"], "No tenemos")
        self.assertEqual(resultado["finanzas"]["ingresos_totales"], 2500000.0)
        self.assertEqual(resultado["finanzas"]["costos_fijos"], 280000.0)
        self.assertEqual(resultado["finanzas"]["costos_variables"], 400000.0)
        self.assertEqual(resultado["finanzas"]["saldo_caja"], 1820000.0)
        self.assertEqual(resultado["finanzas"]["gastos_personales"], 300000.0)
        self.assertEqual(resultado["finanzas"]["estado_caja"], "Positivo")
        self.assertIn("Empanada", resultado["productos_costeados"])
        self.assertIn("Mezcla de Finanzas Personales", resultado["problematicas"])
        self.assertIn("Ventas Digitales", resultado["problematicas"])
        self.assertNotIn("#DIV/0!", resultado["resumen_rag"])
        self.assertNotIn("NIVEL 1 - Me organizo", resultado["resumen_rag"])


if __name__ == "__main__":
    unittest.main()

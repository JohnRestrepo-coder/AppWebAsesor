import React from 'react';

const ICONOS_POR_TIPO = {
  success: { className: 'text-success', simbolo: '✔' },
  warning: { className: 'text-warning', simbolo: '⚠' },
  danger: { className: 'text-danger', simbolo: '✖' },
  info: { className: 'text-primary', simbolo: 'ℹ' },
};

export default function DiagnosticoCard({ bitacora, cargando }) {
  const items = bitacora?.diagnostico_items || [];
  const finanzas = bitacora?.finanzas;

  return (
    <div className="wwb-card p-3 mb-3">
      <div className="d-flex justify-content-between align-items-center mb-2">
        <h6 className="fw-bold mb-0" style={{ color: 'var(--wwb-azul)' }}>📋 Diagnóstico de Bitácora</h6>
        {bitacora?.origen && (
          <span className="badge bg-light text-secondary border" style={{ fontSize: '0.65rem' }}>
            {bitacora.origen}
          </span>
        )}
      </div>

      {cargando ? (
        <div className="small text-muted">Analizando bitácora...</div>
      ) : items.length > 0 ? (
        <ul className="list-unstyled small mb-0 d-flex flex-column gap-2">
          {items.map((item, idx) => {
            const estilo = ICONOS_POR_TIPO[item.tipo] || ICONOS_POR_TIPO.info;
            return (
              <li key={idx} className={estilo.className}>
                {estilo.simbolo} {item.mensaje}
              </li>
            );
          })}
        </ul>
      ) : (
        <div className="small text-muted">Sin hallazgos registrados en la bitácora.</div>
      )}

      {finanzas && (finanzas.ingresos_totales != null || finanzas.saldo_caja != null) && (
        <div className="mt-3 pt-2 border-top d-flex flex-wrap gap-2 small text-muted">
          {finanzas.ingresos_totales != null && (
            <span>Ingresos: <strong>${Number(finanzas.ingresos_totales).toLocaleString()}</strong></span>
          )}
          {finanzas.saldo_caja != null && (
            <span>Saldo caja: <strong>${Number(finanzas.saldo_caja).toLocaleString()}</strong></span>
          )}
        </div>
      )}
    </div>
  );
}

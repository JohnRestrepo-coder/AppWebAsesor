import React from 'react';

export default function ProblematicasCard({ bitacora, cargando }) {
  const problematicas = bitacora?.problematicas || [];

  return (
    <div className="wwb-card p-3">
      <h6 className="fw-bold mb-2" style={{ color: 'var(--wwb-azul)' }}>⚠️ Problemáticas Clave</h6>
      {cargando ? (
        <div className="small text-muted">Identificando problemáticas...</div>
      ) : problematicas.length > 0 ? (
        <div className="d-flex flex-wrap gap-1">
          {problematicas.map((prob, idx) => (
            <span key={idx} className="badge bg-light text-dark border">
              {prob}
            </span>
          ))}
        </div>
      ) : (
        <div className="small text-muted">Sin problemáticas críticas detectadas.</div>
      )}
    </div>
  );
}

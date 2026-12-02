
import React from 'react';
import {
  ShieldCheck,
  Package,
  Sparkles,
  Lock,
  Clock,
} from 'lucide-react';

import { DemoStatusResponse } from '../../types/demo';

interface DemoBannerProps {
  status: DemoStatusResponse;
}

export const DemoBanner: React.FC<DemoBannerProps> = ({
  status,
}) => {
  if (!status.demo_mode || !status.catalog || !status.ai) {
    return null;
  }

  const { catalog, ai } = status;

  const availableSlots = Math.max(
    0,
    catalog.max_products - catalog.current_products
  );

  const catalogPercentage =
    catalog.max_products > 0
      ? Math.min(
          100,
          (catalog.current_products / catalog.max_products) * 100
        )
      : 100;

  const aiPercentage =
    ai.daily_limit > 0
      ? Math.min(
          100,
          (ai.remaining_today / ai.daily_limit) * 100
        )
      : 0;

  const catalogFull = availableSlots === 0;
  const aiExhausted = ai.remaining_today === 0;

  return (
    <section
      aria-label="Información del modo demo"
      className="rounded-xl border border-amber-200 bg-amber-50/70 p-4 sm:p-5 space-y-4"
    >
      {/* Información general */}
      <div className="flex items-start gap-3">
        <div className="p-2 rounded-lg bg-amber-100 text-amber-700 shrink-0">
          <ShieldCheck className="w-5 h-5" />
        </div>

        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="text-sm font-bold text-amber-900">
              Demo pública interactiva
            </h2>

            <span className="px-2 py-0.5 rounded-full bg-amber-100 text-amber-800 text-[10px] font-bold uppercase tracking-wider">
              Modo Demo
            </span>
          </div>

          <p className="text-xs text-amber-800 leading-relaxed mt-1">
            Explorá el inventario, creá productos de prueba
            y generá recomendaciones de reposición.
            Los productos originales están protegidos.
            El catálogo y el presupuesto de IA son
            compartidos entre todos los visitantes.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">

        {/* Capacidad del catálogo */}
        <div className="rounded-lg border border-amber-100 bg-white p-3.5 space-y-2.5">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-slate-600">
              <Package className="w-4 h-4 shrink-0" />

              <span className="text-xs font-semibold">
                Capacidad del catálogo
              </span>
            </div>

            <span className="text-lg font-bold text-slate-900 tabular-nums">
              {catalog.current_products}/{catalog.max_products}
            </span>
          </div>

          <div
            role="progressbar"
            aria-label="Ocupación del catálogo"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={Math.round(catalogPercentage)}
            className="h-2 rounded-full bg-slate-100 overflow-hidden"
          >
            <div
              className={`h-full rounded-full transition-all duration-300 ${
                catalogFull ? 'bg-amber-500' : 'bg-retail-600'
              }`}
              style={{ width: `${catalogPercentage}%` }}
            />
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
            <span className="flex items-center gap-1">
              <Lock className="w-3 h-3" />
              {catalog.protected_skus.length} SKUs protegidos
            </span>

            <span className={catalogFull ? 'text-amber-700 font-semibold' : ''}>
              {catalogFull
                ? 'Catálogo completo'
                : `${availableSlots} espacios disponibles`}
            </span>
          </div>
        </div>

        {/* Presupuesto diario de Gemini */}
        <div className="rounded-lg border border-amber-100 bg-white p-3.5 space-y-2.5">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-slate-600">
              <Sparkles className="w-4 h-4 text-purple-600 shrink-0" />

              <span className="text-xs font-semibold">
                Presupuesto diario de IA
              </span>
            </div>

            <span className="text-lg font-bold text-slate-900 tabular-nums">
              {ai.remaining_today}/{ai.daily_limit}
            </span>
          </div>

          <div
            role="progressbar"
            aria-label="Presupuesto de IA disponible"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={Math.round(aiPercentage)}
            className="h-2 rounded-full bg-slate-100 overflow-hidden"
          >
            <div
              className={`h-full rounded-full transition-all duration-300 ${
                aiExhausted ? 'bg-amber-500' : 'bg-purple-500'
              }`}
              style={{ width: `${aiPercentage}%` }}
            />
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" />
              Reinicio: 00:00 {ai.reset_timezone}
            </span>

            <span className={aiExhausted ? 'text-amber-700 font-semibold' : ''}>
              {aiExhausted
                ? 'Fallback disponible'
                : 'Cupos restantes'}
            </span>
          </div>
        </div>
      </div>

      <p className="text-[11px] text-amber-800 leading-relaxed">
        Si se agota el presupuesto de Gemini o el servicio
        no está disponible, el análisis continúa funcionando
        mediante el motor determinista de RetailFlow AI.
        No ingreses información personal o confidencial.
      </p>
    </section>
  );
};

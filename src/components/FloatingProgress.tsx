import { useState } from 'react';
import { ChevronDown, ChevronUp, GraduationCap } from 'lucide-react';
import { PlanMetrics } from '../utils/metrics';

interface FloatingProgressProps {
  metrics: PlanMetrics;
  planLabel: string;
}

export function FloatingProgress({ metrics, planLabel }: FloatingProgressProps) {
  const [open, setOpen] = useState(false);
  const pct = Math.min(100, metrics.percentage);

  return (
    <div className="fixed bottom-4 right-4 z-40 w-[min(20rem,calc(100vw-2rem))]">
      <div className="bg-uba-surface dark:bg-uba-night-surface border border-uba-border-strong dark:border-uba-night-border-strong rounded-xl shadow-lg overflow-hidden">
        <button
          type="button"
          onClick={() => setOpen((prev) => !prev)}
          aria-expanded={open}
          aria-controls="floating-progress-body"
          className="w-full px-4 py-3 flex items-center gap-3 text-left cursor-pointer"
        >
          <GraduationCap
            className="w-4 h-4 text-uba-navy dark:text-uba-celeste-light shrink-0"
            aria-hidden="true"
          />
          <div className="min-w-0 flex-1">
            <p className="text-xs text-uba-ink-muted dark:text-uba-night-ink-muted truncate">
              Tu avance
            </p>
            <p className="font-display text-sm font-semibold text-uba-navy dark:text-uba-night-ink tabular-nums">
              {pct}% · {metrics.approvedCount}/{metrics.totalSubjects} aprobadas
            </p>
          </div>
          {open ? (
            <ChevronDown className="w-4 h-4 text-uba-ink-subtle dark:text-uba-night-ink-subtle shrink-0" aria-hidden="true" />
          ) : (
            <ChevronUp className="w-4 h-4 text-uba-ink-subtle dark:text-uba-night-ink-subtle shrink-0" aria-hidden="true" />
          )}
        </button>

        <div
          className="h-1.5 w-full bg-uba-surface-muted dark:bg-uba-night-muted"
          role="progressbar"
          aria-valuenow={pct}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label="Avance general del plan"
        >
          <div
            className="h-full bg-uba-navy dark:bg-uba-celeste transition-all duration-200"
            style={{ width: `${pct}%` }}
          />
        </div>

        {open && (
          <div
            id="floating-progress-body"
            className="px-4 py-3 space-y-3 text-xs text-uba-ink-muted dark:text-uba-night-ink-muted max-h-[60vh] overflow-y-auto"
          >
            <p className="text-uba-ink dark:text-uba-night-ink font-medium">{planLabel}</p>

            <dl className="grid grid-cols-2 gap-2 tabular-nums">
              <div>
                <dt>Restantes</dt>
                <dd className="font-semibold text-uba-navy dark:text-uba-night-ink">
                  {metrics.remainingCount}
                </dd>
              </div>
              <div>
                <dt>En curso / reg.</dt>
                <dd className="font-semibold text-uba-navy dark:text-uba-night-ink">
                  {metrics.cursandoCount + metrics.regularCount}
                </dd>
              </div>
              <div>
                <dt>Habilitadas</dt>
                <dd className="font-semibold text-uba-navy dark:text-uba-night-ink">
                  {metrics.unlockedToEnrollCount}
                </dd>
              </div>
              <div>
                <dt>Promedio</dt>
                <dd className="font-semibold text-uba-navy dark:text-uba-night-ink">
                  {metrics.averageGrade !== null ? metrics.averageGrade.toFixed(2) : '—'}
                </dd>
              </div>
            </dl>

            {metrics.tramos.length > 0 && (
              <div className="space-y-2 pt-2 border-t border-uba-border/70 dark:border-uba-night-border">
                {metrics.tramos.map((t) => (
                  <div key={t.tramo}>
                    <div className="flex justify-between tabular-nums">
                      <span>{t.label}</span>
                      <span className="font-mono">
                        {t.approved}/{t.total} ({t.percentage}%)
                      </span>
                    </div>
                    <div className="mt-1 h-1 w-full rounded-full bg-uba-surface-muted dark:bg-uba-night-muted overflow-hidden">
                      <div
                        className={`h-full ${
                          t.tramo === 'cbc'
                            ? 'bg-uba-celeste dark:bg-uba-celeste-light'
                            : 'bg-uba-navy dark:bg-[#4889c7]'
                        }`}
                        style={{ width: `${Math.min(100, t.percentage)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
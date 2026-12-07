import React, { useState } from 'react';
import { AlertTriangle, CheckCircle2, Upload, X } from 'lucide-react';
import { CurriculumPlan, UserPlanProgress } from '../types/curriculum';
import { validateAndParseImport } from '../utils/storage';

interface ImportModalProps {
  open: boolean;
  activePlan: CurriculumPlan | null;
  onClose: () => void;
  onConfirmImport: (progress: UserPlanProgress, infoMessage: string) => void;
}

export function ImportProgressModal({
  open,
  activePlan,
  onClose,
  onConfirmImport,
}: ImportModalProps) {
  const [rawText, setRawText] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [preview, setPreview] = useState<{
    data: UserPlanProgress;
    count: number;
    warning?: string;
  } | null>(null);

  if (!open || !activePlan) return null;

  const validateText = (text: string) => {
    setRawText(text);
    if (!text.trim()) {
      setError(null);
      setPreview(null);
      return;
    }
    const result = validateAndParseImport(text, activePlan);
    if (!result.ok) {
      setError(result.error);
      setPreview(null);
    } else {
      setError(null);
      setPreview({
        data: result.data,
        count: result.importedSubjectsCount,
        warning: result.warning,
      });
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      validateText(String(reader.result ?? ''));
    };
    reader.readAsText(file);
  };

  const handleApply = () => {
    if (!preview) return;
    const msg = preview.warning
      ? `Avance importado (${preview.count} materias). ${preview.warning}`
      : `Avance importado correctamente (${preview.count} materias).`;
    onConfirmImport(preview.data, msg);
    setRawText('');
    setPreview(null);
    setError(null);
    onClose();
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/50"
      role="dialog"
      aria-modal="true"
      aria-labelledby="import-modal-title"
      onClick={onClose}
    >
      <div
        className="w-full max-w-lg bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 sm:p-6 space-y-4"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2
              id="import-modal-title"
              className="font-display text-lg font-bold text-slate-900 dark:text-slate-100"
            >
              Importar respaldo de avance (.json)
            </h2>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
              Plan activo: {activePlan.carrera} — {activePlan.planNombre}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Cerrar"
            className="p-1.5 text-slate-500 hover:text-slate-900 dark:hover:text-slate-100 cursor-pointer"
          >
            <X className="w-5 h-5" aria-hidden="true" />
          </button>
        </div>

        <label className="flex items-center justify-center gap-2 px-4 py-3 rounded-lg border border-dashed border-slate-300 dark:border-slate-700 hover:border-blue-600 dark:hover:border-blue-400 text-xs font-medium text-slate-700 dark:text-slate-300 cursor-pointer">
          <Upload className="w-4 h-4" aria-hidden="true" />
          <span>Seleccionar archivo .json desde tu dispositivo</span>
          <input
            type="file"
            accept=".json,application/json"
            onChange={handleFileChange}
            className="sr-only"
          />
        </label>

        <div>
          <label
            htmlFor="import-json-textarea"
            className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
          >
            O pegá el contenido JSON del respaldo:
          </label>
          <textarea
            id="import-json-textarea"
            rows={5}
            value={rawText}
            onChange={(e) => validateText(e.target.value)}
            placeholder='{"app": "uba-curriculum-tracker", ...}'
            className="w-full p-3 text-xs font-mono rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100"
          />
        </div>

        {error && (
          <div className="p-3 rounded-lg border border-rose-300 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/40 text-xs text-rose-800 dark:text-rose-300 flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" aria-hidden="true" />
            <span>{error}</span>
          </div>
        )}

        {preview && (
          <div className="p-3 rounded-lg border border-emerald-300 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/40 text-xs text-emerald-800 dark:text-emerald-300 space-y-1">
            <div className="flex items-center gap-2 font-medium">
              <CheckCircle2 className="w-4 h-4 shrink-0" aria-hidden="true" />
              <span>
                Respaldo válido: {preview.count} materia(s) listas para restaurar.
              </span>
            </div>
            {preview.warning && <p>{preview.warning}</p>}
            <p className="text-[11px] opacity-90">
              Al confirmar, se sobrescribirá el avance actual guardado para este plan.
            </p>
          </div>
        )}

        <div className="flex items-center justify-end gap-2 pt-2">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 text-xs font-medium rounded-lg border border-slate-300 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer"
          >
            Cancelar
          </button>
          <button
            type="button"
            disabled={!preview}
            onClick={handleApply}
            className="px-4 py-2 text-xs font-medium rounded-lg bg-blue-700 hover:bg-blue-800 disabled:opacity-50 disabled:cursor-not-allowed text-white cursor-pointer"
          >
            Sobrescribir e importar
          </button>
        </div>
      </div>
    </div>
  );
}

interface ResetModalProps {
  open: boolean;
  planName: string;
  onClose: () => void;
  onConfirmReset: () => void;
}

export function ResetProgressModal({
  open,
  planName,
  onClose,
  onConfirmReset,
}: ResetModalProps) {
  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/50"
      role="dialog"
      aria-modal="true"
      aria-labelledby="reset-modal-title"
      onClick={onClose}
    >
      <div
        className="w-full max-w-md bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 sm:p-6 space-y-4"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start gap-3">
          <AlertTriangle
            className="w-5 h-5 text-rose-600 dark:text-rose-400 shrink-0 mt-0.5"
            aria-hidden="true"
          />
          <div>
            <h2
              id="reset-modal-title"
              className="font-display text-base font-bold text-slate-900 dark:text-slate-100"
            >
              ¿Reiniciar avance de este plan?
            </h2>
            <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400">
              Se borrarán todas las materias aprobadas, notas, optativas y requisitos guardados en este navegador para{' '}
              <strong className="text-slate-900 dark:text-slate-200">
                {planName}
              </strong>
              . Esta acción no afecta a otros planes ni a respaldos ya exportados.
            </p>
          </div>
        </div>

        <div className="flex items-center justify-end gap-2 pt-2">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 text-xs font-medium rounded-lg border border-slate-300 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer"
          >
            Cancelar
          </button>
          <button
            type="button"
            onClick={() => {
              onConfirmReset();
              onClose();
            }}
            className="px-4 py-2 text-xs font-medium rounded-lg bg-rose-600 hover:bg-rose-700 text-white cursor-pointer"
          >
            Sí, reiniciar plan
          </button>
        </div>
      </div>
    </div>
  );
}

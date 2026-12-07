import React, { useState } from 'react';
import { Award, BookMarked, Globe, Plus, Trash2 } from 'lucide-react';
import {
  CurriculumPlan,
  SubjectStatus,
  UserElectiveEntry,
  UserPlanProgress,
  UserRequirementProgress,
} from '../types/curriculum';
import { PlanMetrics } from '../utils/metrics';

interface ComplementaryRequirementsProps {
  plan: CurriculumPlan;
  progress: UserPlanProgress;
  metrics: PlanMetrics;
  onUpdateElectives: (next: UserElectiveEntry[]) => void;
  onUpdateLanguage: (
    languageId: string,
    next: UserRequirementProgress
  ) => void;
  onUpdateOtherRequirement: (
    reqId: string,
    next: UserRequirementProgress
  ) => void;
}

export function ComplementaryRequirements({
  plan,
  progress,
  metrics,
  onUpdateElectives,
  onUpdateLanguage,
  onUpdateOtherRequirement,
}: ComplementaryRequirementsProps) {
  const [newTitle, setNewTitle] = useState('');
  const [newCode, setNewCode] = useState('');
  const [newType, setNewType] = useState<'optativa' | 'seminario'>('optativa');
  const [newCredits, setNewCredits] = useState('');

  const comp = plan.requisitosComplementarios;
  const optativasCfg = comp?.optativas;
  const seminariosCfg = comp?.seminarios;
  const idiomasCfg = comp?.idiomas ?? [];
  const otrosCfg = comp?.otrosRequisitos ?? [];

  const handleAddElective = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = newTitle.trim();
    if (!trimmed) return;

    const entry: UserElectiveEntry = {
      id: `custom-${Date.now()}`,
      codigo: newCode.trim() || undefined,
      nombre: trimmed,
      tipo: newType,
      estado: 'pendiente',
      creditos: newCredits ? Number(newCredits) : undefined,
      nota: null,
    };

    onUpdateElectives([...progress.electivas, entry]);
    setNewTitle('');
    setNewCode('');
    setNewCredits('');
  };

  const handleAddSuggested = (
    item: { id: string; codigo?: string; nombre: string; creditos?: number },
    tipo: 'optativa' | 'seminario'
  ) => {
    if (progress.electivas.some((e) => e.id === item.id)) return;
    const entry: UserElectiveEntry = {
      id: item.id,
      codigo: item.codigo,
      nombre: item.nombre,
      tipo,
      estado: 'pendiente',
      creditos: item.creditos,
      nota: null,
    };
    onUpdateElectives([...progress.electivas, entry]);
  };

  const handleUpdateElectiveEntry = (
    id: string,
    patch: Partial<UserElectiveEntry>
  ) => {
    onUpdateElectives(
      progress.electivas.map((item) =>
        item.id === id ? { ...item, ...patch } : item
      )
    );
  };

  const handleRemoveElective = (id: string) => {
    onUpdateElectives(progress.electivas.filter((item) => item.id !== id));
  };

  const optativasList = progress.electivas.filter((e) => e.tipo === 'optativa');
  const seminariosList = progress.electivas.filter(
    (e) => e.tipo === 'seminario'
  );

  return (
    <div className="space-y-6">
      {/* Overview strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-500 dark:text-slate-400">Optativas</p>
          <p className="mt-1 font-display text-xl font-bold text-slate-900 dark:text-slate-100 tabular-nums">
            {metrics.complementary.optativasApproved}
            {metrics.complementary.optativasRequired > 0
              ? ` / ${metrics.complementary.optativasRequired}`
              : ''}
          </p>
          {metrics.complementary.optativasCreditsRequired > 0 && (
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-400 tabular-nums">
              {metrics.complementary.optativasCreditsApproved} /{' '}
              {metrics.complementary.optativasCreditsRequired} créditos
            </p>
          )}
        </div>

        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-500 dark:text-slate-400">Seminarios</p>
          <p className="mt-1 font-display text-xl font-bold text-slate-900 dark:text-slate-100 tabular-nums">
            {metrics.complementary.seminariosApproved}
            {metrics.complementary.seminariosRequired > 0
              ? ` / ${metrics.complementary.seminariosRequired}`
              : ''}
          </p>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            {seminariosCfg ? 'Según requisitos del plan' : 'Carga libre'}
          </p>
        </div>

        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-500 dark:text-slate-400">Idiomas</p>
          <p className="mt-1 font-display text-xl font-bold text-slate-900 dark:text-slate-100 tabular-nums">
            {metrics.complementary.idiomasApproved} /{' '}
            {metrics.complementary.idiomasTotal}
          </p>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            Niveles acreditados
          </p>
        </div>

        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Otros requisitos
          </p>
          <p className="mt-1 font-display text-xl font-bold text-slate-900 dark:text-slate-100 tabular-nums">
            {metrics.complementary.otrosApproved} /{' '}
            {metrics.complementary.otrosTotal}
          </p>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            Tesis, prácticas y créditos
          </p>
        </div>
      </div>

      {/* Add Optativa / Seminario Form */}
      <section className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 sm:p-5">
        <div className="flex items-center gap-2 mb-3">
          <BookMarked className="w-4 h-4 text-blue-700 dark:text-blue-400" aria-hidden="true" />
          <h2 className="font-display text-base font-bold text-slate-900 dark:text-slate-100">
            Registrar optativa o seminario
          </h2>
        </div>

        <form
          onSubmit={handleAddElective}
          className="grid grid-cols-1 sm:grid-cols-12 gap-3"
        >
          <div className="sm:col-span-3">
            <label
              htmlFor="elective-type"
              className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
            >
              Tipo
            </label>
            <select
              id="elective-type"
              value={newType}
              onChange={(e) =>
                setNewType(e.target.value as 'optativa' | 'seminario')
              }
              className="w-full h-10 px-3 text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
            >
              <option value="optativa">Materia optativa</option>
              <option value="seminario">Seminario</option>
            </select>
          </div>

          <div className="sm:col-span-2">
            <label
              htmlFor="elective-code"
              className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
            >
              Código (opc.)
            </label>
            <input
              id="elective-code"
              type="text"
              value={newCode}
              onChange={(e) => setNewCode(e.target.value)}
              placeholder="OPT-04"
              className="w-full h-10 px-3 text-sm font-mono rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
            />
          </div>

          <div className="sm:col-span-4">
            <label
              htmlFor="elective-name"
              className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
            >
              Nombre de la materia o seminario
            </label>
            <input
              id="elective-name"
              type="text"
              required
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              placeholder="Ej: Seminario de Tesis / Optativa..."
              className="w-full h-10 px-3 text-sm rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
            />
          </div>

          <div className="sm:col-span-1">
            <label
              htmlFor="elective-credits"
              className="block text-xs font-medium text-slate-600 dark:text-slate-400 mb-1"
            >
              Créd.
            </label>
            <input
              id="elective-credits"
              type="number"
              min={0}
              value={newCredits}
              onChange={(e) => setNewCredits(e.target.value)}
              placeholder="4"
              className="w-full h-10 px-2.5 text-sm font-mono tabular-nums rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
            />
          </div>

          <div className="sm:col-span-2 flex items-end">
            <button
              type="submit"
              className="w-full h-10 inline-flex items-center justify-center gap-1.5 px-4 text-sm font-medium rounded-lg bg-blue-700 hover:bg-blue-800 text-white transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              <Plus className="w-4 h-4 shrink-0" aria-hidden="true" />
              <span>Agregar</span>
            </button>
          </div>
        </form>
      </section>

      {/* Optativas & Seminarios lists */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ElectiveBlock
          title="Materias optativas"
          description={optativasCfg?.descripcion}
          suggested={optativasCfg?.sugeridas ?? []}
          entries={optativasList}
          tipo="optativa"
          onAddSuggested={(item) => handleAddSuggested(item, 'optativa')}
          onUpdateEntry={handleUpdateElectiveEntry}
          onRemoveEntry={handleRemoveElective}
        />

        <ElectiveBlock
          title="Seminarios"
          description={seminariosCfg?.descripcion}
          suggested={seminariosCfg?.sugeridos ?? []}
          entries={seminariosList}
          tipo="seminario"
          onAddSuggested={(item) => handleAddSuggested(item, 'seminario')}
          onUpdateEntry={handleUpdateElectiveEntry}
          onRemoveEntry={handleRemoveElective}
        />
      </div>

      {/* Idiomas & Otros Requisitos */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 sm:p-5 space-y-4">
          <div className="flex items-center gap-2">
            <Globe className="w-4 h-4 text-blue-700 dark:text-blue-400" aria-hidden="true" />
            <h2 className="font-display text-base font-bold text-slate-900 dark:text-slate-100">
              Nivel de idioma exigido
            </h2>
          </div>

          {idiomasCfg.length === 0 ? (
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Este plan no tiene requisitos de idioma cargados en su configuración.
            </p>
          ) : (
            <div className="divide-y divide-slate-100 dark:divide-slate-800">
              {idiomasCfg.map((lang) => {
                const current = progress.idiomas[lang.id] ?? {
                  estado: 'pendiente',
                  nota: null,
                };
                return (
                  <div
                    key={lang.id}
                    className="py-3 first:pt-0 last:pb-0 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                  >
                    <div>
                      <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                        {lang.idioma} · {lang.nivelExigido}
                      </p>
                      {lang.descripcion && (
                        <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
                          {lang.descripcion}
                        </p>
                      )}
                    </div>

                    <select
                      aria-label={`Estado de ${lang.idioma}`}
                      value={current.estado}
                      onChange={(e) =>
                        onUpdateLanguage(lang.id, {
                          ...current,
                          estado: e.target.value as
                            | 'pendiente'
                            | 'en_curso'
                            | 'aprobado',
                        })
                      }
                      className="h-9 px-2.5 text-xs font-medium rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 shrink-0 cursor-pointer"
                    >
                      <option value="pendiente">Pendiente</option>
                      <option value="en_curso">En curso</option>
                      <option value="aprobado">Aprobado / Acreditado</option>
                    </select>
                  </div>
                );
              })}
            </div>
          )}
        </section>

        <section className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 sm:p-5 space-y-4">
          <div className="flex items-center gap-2">
            <Award className="w-4 h-4 text-blue-700 dark:text-blue-400" aria-hidden="true" />
            <h2 className="font-display text-base font-bold text-slate-900 dark:text-slate-100">
              Tesis, prácticas y otros requisitos
            </h2>
          </div>

          {otrosCfg.length === 0 ? (
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Este plan no tiene requisitos adicionales (tesis, práctica profesional o créditos) cargados aún.
            </p>
          ) : (
            <div className="divide-y divide-slate-100 dark:divide-slate-800">
              {otrosCfg.map((req) => {
                const current = progress.otrosRequisitos[req.id] ?? {
                  estado: 'pendiente',
                  valorActual: null,
                };
                return (
                  <div
                    key={req.id}
                    className="py-3 first:pt-0 last:pb-0 space-y-2"
                  >
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                      <div>
                        <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                          {req.nombre}
                        </p>
                        {req.descripcion && (
                          <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
                            {req.descripcion}
                          </p>
                        )}
                      </div>

                      <select
                        aria-label={`Estado de ${req.nombre}`}
                        value={current.estado}
                        onChange={(e) =>
                          onUpdateOtherRequirement(req.id, {
                            ...current,
                            estado: e.target.value as
                              | 'pendiente'
                              | 'en_curso'
                              | 'aprobado',
                          })
                        }
                        className="h-9 px-2.5 text-xs font-medium rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 shrink-0 cursor-pointer"
                      >
                        <option value="pendiente">Pendiente</option>
                        <option value="en_curso">En curso</option>
                        <option value="aprobado">Completado</option>
                      </select>
                    </div>

                    {typeof req.valorObjetivo === 'number' && (
                      <div className="flex items-center gap-2 text-xs text-slate-600 dark:text-slate-400">
                        <label htmlFor={`req-val-${req.id}`}>
                          Avance ({req.unidad ?? 'unidades'}):
                        </label>
                        <input
                          id={`req-val-${req.id}`}
                          type="number"
                          min={0}
                          max={req.valorObjetivo * 2}
                          value={current.valorActual ?? ''}
                          onChange={(e) =>
                            onUpdateOtherRequirement(req.id, {
                              ...current,
                              valorActual:
                                e.target.value === ''
                                  ? null
                                  : Number(e.target.value),
                            })
                          }
                          placeholder="0"
                          className="w-24 h-8 px-2 text-xs font-mono tabular-nums rounded border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
                        />
                        <span className="font-mono tabular-nums">
                          / {req.valorObjetivo} {req.unidad ?? ''}
                        </span>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

function ElectiveBlock({
  title,
  description,
  suggested,
  entries,
  tipo,
  onAddSuggested,
  onUpdateEntry,
  onRemoveEntry,
}: {
  title: string;
  description?: string;
  suggested: Array<{
    id: string;
    codigo?: string;
    nombre: string;
    creditos?: number;
  }>;
  entries: UserElectiveEntry[];
  tipo: 'optativa' | 'seminario';
  onAddSuggested: (item: {
    id: string;
    codigo?: string;
    nombre: string;
    creditos?: number;
  }) => void;
  onUpdateEntry: (id: string, patch: Partial<UserElectiveEntry>) => void;
  onRemoveEntry: (id: string) => void;
}) {
  const existingIds = new Set(entries.map((e) => e.id));
  const availableSuggested = suggested.filter((s) => !existingIds.has(s.id));

  return (
    <section className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 sm:p-5 space-y-4">
      <div>
        <h2 className="font-display text-base font-bold text-slate-900 dark:text-slate-100">
          {title}
        </h2>
        {description && (
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            {description}
          </p>
        )}
      </div>

      {entries.length === 0 ? (
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Todavía no registraste {tipo === 'optativa' ? 'optativas' : 'seminarios'} en este plan.
        </p>
      ) : (
        <div className="divide-y divide-slate-100 dark:divide-slate-800 border border-slate-200 dark:border-slate-800 rounded-lg">
          {entries.map((entry) => (
            <div key={entry.id} className="p-3 space-y-2">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                    {entry.codigo ? `${entry.codigo} · ` : ''}
                    {entry.nombre}
                  </p>
                  {typeof entry.creditos === 'number' && (
                    <p className="text-xs text-slate-500 dark:text-slate-400 tabular-nums">
                      {entry.creditos} créditos
                    </p>
                  )}
                </div>

                <button
                  type="button"
                  onClick={() => onRemoveEntry(entry.id)}
                  aria-label={`Quitar ${entry.nombre}`}
                  className="p-1.5 text-slate-400 hover:text-rose-600 dark:hover:text-rose-400 transition-colors cursor-pointer"
                >
                  <Trash2 className="w-4 h-4" aria-hidden="true" />
                </button>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <select
                  aria-label={`Estado de ${entry.nombre}`}
                  value={entry.estado}
                  onChange={(e) =>
                    onUpdateEntry(entry.id, {
                      estado: e.target.value as SubjectStatus,
                    })
                  }
                  className="h-8 px-2 text-xs rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 cursor-pointer"
                >
                  <option value="pendiente">Pendiente</option>
                  <option value="cursando">Cursando</option>
                  <option value="regular">Regular</option>
                  <option value="aprobada">Aprobada</option>
                  <option value="equivalencia">Equivalencia</option>
                </select>

                <input
                  type="number"
                  min={0}
                  max={10}
                  step={0.5}
                  value={entry.nota ?? ''}
                  onChange={(e) => {
                    const val = e.target.value;
                    if (val === '') {
                      onUpdateEntry(entry.id, { nota: null });
                      return;
                    }
                    const n = Number(val);
                    if (!Number.isNaN(n) && n >= 0 && n <= 10) {
                      onUpdateEntry(entry.id, { nota: n });
                    }
                  }}
                  placeholder="Nota"
                  aria-label={`Nota de ${entry.nombre}`}
                  className="w-20 h-8 px-2 text-xs font-mono tabular-nums rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
                />
              </div>
            </div>
          ))}
        </div>
      )}

      {availableSuggested.length > 0 && (
        <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
          <p className="text-xs font-medium text-slate-600 dark:text-slate-400 mb-2">
            Sugeridas del plan (clic para agregar):
          </p>
          <div className="space-y-1.5">
            {availableSuggested.map((sug) => (
              <button
                key={sug.id}
                type="button"
                onClick={() => onAddSuggested(sug)}
                className="w-full px-3 py-2 text-left text-xs rounded-lg border border-dashed border-slate-300 dark:border-slate-700 hover:border-blue-600 dark:hover:border-blue-400 hover:bg-blue-50/40 dark:hover:bg-blue-950/30 transition-colors flex items-center justify-between gap-2 cursor-pointer"
              >
                <span className="text-slate-700 dark:text-slate-300 truncate">
                  {sug.codigo ? `${sug.codigo} · ` : ''}
                  {sug.nombre}
                </span>
                <span className="text-blue-700 dark:text-blue-400 font-medium whitespace-nowrap shrink-0">
                  + Agregar
                </span>
              </button>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}

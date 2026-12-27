/**
 * @license
 * Copyright (c) 2026 [Tu Nombre o Empresa]. Todos los derechos reservados.
 * Software propietario — prohibida su copia, redistribución o reventa sin autorización.
 */

import { useCallback, useEffect, useMemo, useState } from 'react';
import { AlertCircle, CheckCircle2, X } from 'lucide-react';
import {
  ImportProgressModal,
  ResetProgressModal,
} from './components/BackupModals';
import { ComplementaryRequirements } from './components/ComplementaryRequirements';
import { ActiveTab, Header } from './components/Header';
import { PlanSelectorBar } from './components/PlanSelectorBar';
import { ProgressSummary } from './components/ProgressSummary';
import { FloatingProgress } from './components/FloatingProgress';
import { StatusFilter, SubjectFilters } from './components/SubjectFilters';
import { SubjectDetailDrawer } from './components/SubjectDetailDrawer';
import { SubjectList } from './components/SubjectList';
import {
  CurriculumPlan,
  PlanCatalogEntry,
  SubjectStatus,
  UserElectiveEntry,
  UserPlanProgress,
  UserRequirementProgress,
  UserSubjectProgress,
} from './types/curriculum';
import { evaluateSubjectCorrelatives } from './utils/correlatives';
import { computePlanMetrics } from './utils/metrics';
import { fetchCurriculumPlan, fetchPlanCatalog } from './utils/planLoader';
import {
  buildExportBackupJson,
  createEmptyProgress,
  downloadJsonFile,
  loadPlanProgress,
  loadPreferences,
  resetPlanProgress,
  savePlanProgress,
  savePreferences,
} from './utils/storage';

export default function App() {
  const initialPrefs = useMemo(() => loadPreferences(), []);
  const [theme, setTheme] = useState<'light' | 'dark'>(
    initialPrefs.theme ?? 'light'
  );
  const [activeTab, setActiveTab] = useState<ActiveTab>('plan');

  const [catalog, setCatalog] = useState<PlanCatalogEntry[]>([]);
  const [selectedPlanId, setSelectedPlanId] = useState<string>(
    initialPrefs.lastPlanId ?? ''
  );
  const [planCache, setPlanCache] = useState<Record<string, CurriculumPlan>>({});
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [planLoading, setPlanLoading] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [progress, setProgress] = useState<UserPlanProgress>(() =>
    createEmptyProgress(initialPrefs.lastPlanId ?? 'default')
  );

  // Filters
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('todas');
  const [cycleFilter, setCycleFilter] = useState('todos');
  const [onlyUnlockedToggle, setOnlyUnlockedToggle] = useState(false);

  // Detail & Modals
  const [selectedSubjectId, setSelectedSubjectId] = useState<string | null>(
    null
  );
  const [importModalOpen, setImportModalOpen] = useState(false);
  const [resetModalOpen, setResetModalOpen] = useState(false);
  const [feedbackBanner, setFeedbackBanner] = useState<{
    type: 'success' | 'error';
    message: string;
  } | null>(null);

  // Sync theme with <html> class and preferences
  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    savePreferences({ lastPlanId: selectedPlanId, theme });
  }, [theme, selectedPlanId]);

  const loadCatalog = useCallback(async () => {
    setCatalogLoading(true);
    setLoadError(null);
    try {
      const entries = await fetchPlanCatalog();
      setCatalog(entries);
      if (entries.length > 0) {
        setSelectedPlanId((prev) => {
          if (prev && entries.some((e) => e.id === prev)) return prev;
          return entries[0].id;
        });
      }
    } catch (err) {
      setLoadError(
        err instanceof Error
          ? err.message
          : 'Error inesperado al cargar el catálogo de planes.'
      );
    } finally {
      setCatalogLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadCatalog();
  }, [loadCatalog]);

  // Load selected plan JSON on demand
  useEffect(() => {
    if (!selectedPlanId) return;
    const cached = planCache[selectedPlanId];
    if (cached) {
      setProgress(loadPlanProgress(cached.id));
      setSelectedSubjectId(null);
      setCycleFilter('todos');
      return;
    }

    const catalogEntry = catalog.find((c) => c.id === selectedPlanId);
    if (!catalogEntry) return;

    let cancelled = false;
    setPlanLoading(true);
    setLoadError(null);

    fetchCurriculumPlan(catalogEntry.archivo)
      .then((plan) => {
        if (cancelled) return;
        setPlanCache((prev) => ({ ...prev, [plan.id]: plan }));
        setProgress(loadPlanProgress(plan.id));
        setSelectedSubjectId(null);
        setCycleFilter('todos');
      })
      .catch((err) => {
        if (cancelled) return;
        setLoadError(
          err instanceof Error
            ? err.message
            : 'No se pudo cargar el archivo JSON del plan seleccionado.'
        );
      })
      .finally(() => {
        if (!cancelled) setPlanLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [selectedPlanId, catalog, planCache]);

  const activePlan = selectedPlanId ? planCache[selectedPlanId] ?? null : null;

  const updateProgress = useCallback(
    (updater: (prev: UserPlanProgress) => UserPlanProgress) => {
      setProgress((prev) => {
        const next = updater(prev);
        savePlanProgress(next);
        return next;
      });
    },
    []
  );

  const handleChangeSubjectStatus = useCallback(
    (subjectId: string, estado: SubjectStatus) => {
      updateProgress((prev) => {
        const existing = prev.materias[subjectId] ?? { estado: 'pendiente' };
        return {
          ...prev,
          materias: {
            ...prev.materias,
            [subjectId]: {
              ...existing,
              estado,
            },
          },
        };
      });
    },
    [updateProgress]
  );

  const handleUpdateSubjectDetail = useCallback(
    (subjectId: string, nextEntry: UserSubjectProgress) => {
      updateProgress((prev) => ({
        ...prev,
        materias: {
          ...prev.materias,
          [subjectId]: nextEntry,
        },
      }));
    },
    [updateProgress]
  );

  const handleUpdateElectives = useCallback(
    (electivas: UserElectiveEntry[]) => {
      updateProgress((prev) => ({ ...prev, electivas }));
    },
    [updateProgress]
  );

  const handleUpdateLanguage = useCallback(
    (languageId: string, next: UserRequirementProgress) => {
      updateProgress((prev) => ({
        ...prev,
        idiomas: {
          ...prev.idiomas,
          [languageId]: next,
        },
      }));
    },
    [updateProgress]
  );

  const handleUpdateOtherRequirement = useCallback(
    (reqId: string, next: UserRequirementProgress) => {
      updateProgress((prev) => ({
        ...prev,
        otrosRequisitos: {
          ...prev.otrosRequisitos,
          [reqId]: next,
        },
      }));
    },
    [updateProgress]
  );

  const handleExportBackup = useCallback(() => {
    if (!activePlan) return;
    const json = buildExportBackupJson(activePlan, progress);
    const dateStamp = new Date().toISOString().slice(0, 10);
    downloadJsonFile(`respaldo-${activePlan.id}-${dateStamp}.json`, json);
    setFeedbackBanner({
      type: 'success',
      message: `Respaldo exportado para ${activePlan.carrera} (${activePlan.planNombre}).`,
    });
  }, [activePlan, progress]);

  const handleConfirmImport = useCallback(
    (imported: UserPlanProgress, infoMessage: string) => {
      savePlanProgress(imported);
      setProgress(imported);
      setFeedbackBanner({ type: 'success', message: infoMessage });
    },
    []
  );

  const handleConfirmReset = useCallback(() => {
    if (!activePlan) return;
    const empty = resetPlanProgress(activePlan.id);
    setProgress(empty);
    setFeedbackBanner({
      type: 'success',
      message: `Se reinició el avance local de ${activePlan.carrera}.`,
    });
  }, [activePlan]);

  const metrics = useMemo(() => {
    if (!activePlan) return null;
    return computePlanMetrics(activePlan, progress);
  }, [activePlan, progress]);

  const availableCycles = useMemo(() => {
    if (!activePlan) return [];
    const set = new Set<string>();
    for (const m of activePlan.materias) {
      if (m.ciclo?.trim()) set.add(m.ciclo.trim());
    }
    return Array.from(set);
  }, [activePlan]);

  const filteredSubjects = useMemo(() => {
    if (!activePlan) return [];
    const q = searchQuery.trim().toLowerCase();

    return activePlan.materias.filter((subject) => {
      if (q) {
        const matchesName = subject.nombre.toLowerCase().includes(q);
        const matchesCode = subject.codigo.toLowerCase().includes(q);
        if (!matchesName && !matchesCode) return false;
      }

      if (cycleFilter === 'tramo:cbc' && subject.tramo !== 'cbc') {
        return false;
      }
      if (cycleFilter === 'tramo:carrera' && subject.tramo !== 'carrera') {
        return false;
      }
      if (cycleFilter.startsWith('ciclo:')) {
        const targetCycle = cycleFilter.slice(6);
        if ((subject.ciclo?.trim() ?? '') !== targetCycle) return false;
      }

      const evalResult = evaluateSubjectCorrelatives(
        subject,
        activePlan,
        progress.materias,
        progress.electivas
      );

      if (onlyUnlockedToggle && evalResult.availability !== 'habilitada') {
        return false;
      }

      if (statusFilter === 'habilitada') {
        return evalResult.availability === 'habilitada';
      }
      if (statusFilter === 'bloqueada') {
        return evalResult.availability === 'bloqueada';
      }
      if (statusFilter === 'en_curso') {
        return (
          evalResult.availability === 'cursando' ||
          evalResult.availability === 'regular'
        );
      }
      if (statusFilter === 'aprobada') {
        return evalResult.availability === 'aprobada';
      }

      return true;
    });
  }, [
    activePlan,
    searchQuery,
    cycleFilter,
    onlyUnlockedToggle,
    statusFilter,
    progress.materias,
    progress.electivas,
  ]);

  const selectedSubject = useMemo(() => {
    if (!activePlan || !selectedSubjectId) return null;
    return activePlan.materias.find((m) => m.id === selectedSubjectId) ?? null;
  }, [activePlan, selectedSubjectId]);

  return (
    <div id="top" className="min-h-screen flex flex-col bg-uba-canvas dark:bg-uba-night text-uba-ink dark:text-uba-night-ink">
      <Header
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        onExportBackup={handleExportBackup}
        canExport={Boolean(activePlan)}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
        <PlanSelectorBar
          catalog={catalog}
          selectedPlanId={selectedPlanId}
          activePlan={activePlan}
          onSelectPlan={(id) => {
            setSelectedPlanId(id);
            setFeedbackBanner(null);
          }}
          onOpenImportModal={() => setImportModalOpen(true)}
          onOpenResetModal={() => setResetModalOpen(true)}
          theme={theme}
          onToggleTheme={() =>
            setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))
          }
        />

        {feedbackBanner && (
          <div
            role="status"
            className={`px-4 py-3 rounded-xl border text-xs sm:text-sm flex items-center justify-between gap-3 ${
              feedbackBanner.type === 'success'
                ? 'bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800 text-emerald-800 dark:text-emerald-300'
                : 'bg-rose-50 dark:bg-rose-950/40 border-rose-200 dark:border-rose-800 text-rose-800 dark:text-rose-300'
            }`}
          >
            <div className="flex items-center gap-2">
              {feedbackBanner.type === 'success' ? (
                <CheckCircle2 className="w-4 h-4 shrink-0" aria-hidden="true" />
              ) : (
                <AlertCircle className="w-4 h-4 shrink-0" aria-hidden="true" />
              )}
              <span>{feedbackBanner.message}</span>
            </div>
            <button
              type="button"
              onClick={() => setFeedbackBanner(null)}
              aria-label="Descartar aviso"
              className="p-1 opacity-70 hover:opacity-100 cursor-pointer"
            >
              <X className="w-4 h-4" aria-hidden="true" />
            </button>
          </div>
        )}

        {loadError && (
          <div className="p-4 rounded-xl border border-rose-300 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/40 text-sm text-rose-800 dark:text-rose-300 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-start gap-2">
              <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" aria-hidden="true" />
              <span>{loadError}</span>
            </div>
            <button
              type="button"
              onClick={() => void loadCatalog()}
              className="px-3 py-1.5 text-xs font-medium rounded-lg bg-rose-700 hover:bg-rose-800 text-white shrink-0 cursor-pointer"
            >
              Reintentar
            </button>
          </div>
        )}

        {catalogLoading || planLoading ? (
          <LoadingSkeleton />
        ) : !activePlan || !metrics ? (
          <div className="bg-uba-surface dark:bg-uba-night-surface border border-uba-border dark:border-uba-night-border rounded-xl p-8 text-center text-sm text-uba-ink-muted dark:text-uba-night-ink-muted">
            Seleccioná una facultad y carrera para comenzar.
          </div>
        ) : (
          <>
            <ProgressSummary metrics={metrics} />

            {activeTab === 'plan' ? (
              <div className="space-y-5">
                <SubjectFilters
                  searchQuery={searchQuery}
                  onSearchChange={setSearchQuery}
                  statusFilter={statusFilter}
                  onStatusFilterChange={setStatusFilter}
                  cycleFilter={cycleFilter}
                  onCycleFilterChange={setCycleFilter}
                  availableCycles={availableCycles}
                  onlyUnlockedToggle={onlyUnlockedToggle}
                  onToggleOnlyUnlocked={() =>
                    setOnlyUnlockedToggle((prev) => !prev)
                  }
                  totalFiltered={filteredSubjects.length}
                  totalSubjects={activePlan.materias.length}
                />

                <SubjectList
                  plan={activePlan}
                  subjects={filteredSubjects}
                  progressMap={progress.materias}
                  electivas={progress.electivas}
                  selectedSubjectId={selectedSubjectId}
                  onSelectSubject={setSelectedSubjectId}
                  onChangeStatus={handleChangeSubjectStatus}
                  onClearFilters={() => {
                    setSearchQuery('');
                    setStatusFilter('todas');
                    setCycleFilter('todos');
                    setOnlyUnlockedToggle(false);
                  }}
                />
              </div>
            ) : (
              <ComplementaryRequirements
                plan={activePlan}
                progress={progress}
                metrics={metrics}
                onUpdateElectives={handleUpdateElectives}
                onUpdateLanguage={handleUpdateLanguage}
                onUpdateOtherRequirement={handleUpdateOtherRequirement}
              />
            )}
          </>
        )}
      </main>

      <footer className="border-t border-uba-border dark:border-uba-night-border bg-uba-surface dark:bg-uba-night-surface py-4 px-4 sm:px-6 lg:px-8 text-xs text-uba-ink-subtle dark:text-uba-night-ink-muted">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
          <span className="font-medium text-uba-navy dark:text-uba-night-ink">
            UBA Curriculum Tracker
            <span className="font-normal text-uba-ink-subtle dark:text-uba-night-ink-muted">
              {' '}· Datos guardados localmente en tu navegador
            </span>
          </span>
          <span>Sitio estático compatible con GitHub Pages</span>
        </div>
      </footer>
        {activePlan && metrics && (
          <FloatingProgress
            metrics={metrics}
            planLabel={`${activePlan.carrera} — ${activePlan.planNombre}`}
          />
        )}

      {activePlan && (
        <SubjectDetailDrawer
          plan={activePlan}
          subject={selectedSubject}
          progressMap={progress.materias}
          electivas={progress.electivas}
          onClose={() => setSelectedSubjectId(null)}
          onSelectSubject={setSelectedSubjectId}
          onUpdateSubject={handleUpdateSubjectDetail}
        />
      )}

      <ImportProgressModal
        open={importModalOpen}
        activePlan={activePlan}
        onClose={() => setImportModalOpen(false)}
        onConfirmImport={handleConfirmImport}
      />

      <ResetProgressModal
        open={resetModalOpen}
        planName={
          activePlan ? `${activePlan.carrera} — ${activePlan.planNombre}` : ''
        }
        onClose={() => setResetModalOpen(false)}
        onConfirmReset={handleConfirmReset}
      />
    </div>
  );
}

function LoadingSkeleton() {
  return (
    <div className="space-y-4 animate-pulse" aria-busy="true" aria-label="Cargando plan">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[0, 1, 2, 3].map((i) => (
          <div
            key={i}
            className="h-28 rounded-xl bg-uba-surface dark:bg-uba-night-surface border border-uba-border dark:border-uba-night-border"
          />
        ))}
      </div>
      <div className="h-64 rounded-xl bg-uba-surface dark:bg-uba-night-surface border border-uba-border dark:border-uba-night-border" />
    </div>
  );
}

export type SubjectStatus =
  | 'pendiente'
  | 'cursando'
  | 'regular'
  | 'aprobada'
  | 'equivalencia';

export type CorrelativeCondition = 'regular' | 'aprobada';

export type CorrelativeRule =
  | string
  | {
      tipo?: 'materia';
      materiaId: string;
      condicion?: CorrelativeCondition;
    }
  | {
      tipo: 'tramoCompleto';
      tramo?: TramoTipo;
      ciclo?: string;
      condicion?: CorrelativeCondition;
      excludeIds?: string[];
      label?: string;
    }
  | {
      tipo: 'anyOf';
      opciones: string[];
      condicion?: CorrelativeCondition;
      label?: string;
    }
  | {
      tipo: 'cantidadMinima';
      cantidad: number;
      condicion?: CorrelativeCondition;
      tramo?: TramoTipo;
      ciclo?: string;
      materiaIds?: string[];
      excludeIds?: string[];
      label?: string;
    }
  | {
      tipo: 'creditosMinimos';
      creditos: number;
      condicion?: CorrelativeCondition;
      tramo?: TramoTipo;
      excludeIds?: string[];
      includeElectivas?: boolean;
      label?: string;
    };

export type TramoTipo = 'cbc' | 'carrera';

export interface Subject {
  id: string;
  codigo: string;
  nombre: string;
  tramo: TramoTipo;
  ciclo?: string;
  anioSugerido?: number;
  cuatrimestreSugerido?: number | string;
  cargaHoraria?: number;
  cargaHorariaTotal?: number;
  creditos?: number;
  esObligatoria?: boolean;
  correlativasCursar?: CorrelativeRule[];
  correlativasFinal?: CorrelativeRule[];
  descripcion?: string;
  opciones?: string[];
}

export interface SuggestedElective {
  id: string;
  codigo?: string;
  nombre: string;
  creditos?: number;
  cargaHoraria?: number;
}

export interface LanguageRequirement {
  id: string;
  idioma: string;
  nivelExigido: string;
  descripcion?: string;
}

export interface OtherRequirement {
  id: string;
  tipo: 'tesis' | 'practica' | 'creditos' | 'otro';
  nombre: string;
  descripcion?: string;
  valorObjetivo?: number;
  unidad?: string;
}

export interface ComplementaryRequirementsConfig {
  optativas?: {
    requeridasCantidad?: number;
    requeridosCreditos?: number;
    descripcion?: string;
    sugeridas?: SuggestedElective[];
  };
  seminarios?: {
    requeridosCantidad?: number;
    descripcion?: string;
    sugeridos?: SuggestedElective[];
  };
  idiomas?: LanguageRequirement[];
  otrosRequisitos?: OtherRequirement[];
}

export interface CurriculumPlan {
  schemaVersion: number;
  id: string;
  facultad: string;
  facultadSigla: string;
  carrera: string;
  planNombre: string;
  anioPlan?: number | string;
  esEjemplo?: boolean;
  fuenteOficial?: string;
  ultimaActualizacion?: string;
  notasPlan?: string;
  reglaCorrelativasPorDefecto?: {
    paraCursar: CorrelativeCondition;
    paraFinal: CorrelativeCondition;
  };
  materias: Subject[];
  requisitosComplementarios?: ComplementaryRequirementsConfig;
}

export interface PlanCatalogEntry {
  id: string;
  facultad: string;
  facultadSigla: string;
  carrera: string;
  planNombre: string;
  archivo: string;
  esEjemplo?: boolean;
  resumen?: string;
}

export interface PlanCatalog {
  schemaVersion: number;
  planes: PlanCatalogEntry[];
}

export interface UserSubjectProgress {
  estado: SubjectStatus;
  nota?: number | null;
  cuatrimestre?: string;
  catedra?: string;
  observaciones?: string;
}

export interface UserElectiveEntry {
  id: string;
  codigo?: string;
  nombre: string;
  tipo: 'optativa' | 'seminario';
  estado: SubjectStatus;
  creditos?: number;
  nota?: number | null;
  cuatrimestre?: string;
}

export interface UserRequirementProgress {
  estado: 'pendiente' | 'en_curso' | 'aprobado';
  valorActual?: number | null;
  nota?: number | null;
  observaciones?: string;
}

export interface UserPlanProgress {
  schemaVersion: number;
  planId: string;
  updatedAt: string;
  materias: Record<string, UserSubjectProgress>;
  electivas: UserElectiveEntry[];
  idiomas: Record<string, UserRequirementProgress>;
  otrosRequisitos: Record<string, UserRequirementProgress>;
}

export interface ExportBackupPayload {
  app: 'uba-curriculum-tracker';
  schemaVersion: number;
  exportedAt: string;
  planId: string;
  planNombre: string;
  carrera: string;
  facultad: string;
  progress: UserPlanProgress;
}

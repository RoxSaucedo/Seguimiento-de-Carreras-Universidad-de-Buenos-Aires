<div align="center">
  <img src="./public/favicon.svg" alt="Emblema de UBA Curriculum Tracker" width="76" height="76" />
  <h1>UBA Curriculum Tracker</h1>
  <p>
    Seguidor modular de avance académico, correlatividades, optativas y requisitos complementarios para carreras de la Universidad de Buenos Aires.
  </p>
  <p>
    <strong>13 facultades</strong> · <strong>126 planes de estudio</strong> · <strong>100% local y estático</strong>
  </p>
</div>

---

## Características principales

- **Catálogo completo de las 13 facultades de la UBA** con carga bajo demanda desde archivos JSON estáticos.
- **Evaluación automática de correlatividades** para cursar y rendir final, incluyendo reglas compuestas:
  - Materia puntual (`regular` o `aprobada`)
  - Tramo o ciclo completo (`tramoCompleto`)
  - Opciones alternativas (`anyOf`)
  - Cantidad mínima de materias (`cantidadMinima`)
  - Créditos mínimos (`creditosMinimos`)
- **Estados académicos y registro personal por materia**: `pendiente`, `cursando`, `regular`, `aprobada` y `equivalencia`, con nota opcional (0 a 10), cuatrimestre, cátedra/turno y observaciones.
- **Panel de resumen e indicador flotante** con porcentaje de avance, materias restantes, promedio académico (calculado sobre materias con nota), desglose por tramo (CBC / Carrera) y por ciclo.
- **Filtros y búsqueda instantánea** por nombre o código, estado, tramo/ciclo y conmutador de *Solo habilitadas para cursar*.
- **Requisitos complementarios**: seguimiento de optativas, seminarios (sugeridos o personalizados), idiomas exigidos, tesis, prácticas profesionales y créditos adicionales.
- **Privacidad total y respaldos portables**: todos los datos se guardan en el `localStorage` del navegador. Permite exportar e importar respaldos en formato `.json` o reiniciar el avance de un plan puntual.
- **Modo claro y modo oscuro** con estética institucional inspirada en la UBA y diseño adaptable a escritorio y móvil.

---

## Facultades y planes incluidos

| Sigla | Facultad | Planes cargados |
| :--- | :--- | :---: |
| **FADU** | Facultad de Arquitectura, Diseño y Urbanismo | 6 |
| **FAUBA** | Facultad de Agronomía | 10 |
| **FCE** | Facultad de Ciencias Económicas | 6 |
| **FCEN** | Facultad de Ciencias Exactas y Naturales | 22 |
| **FD** | Facultad de Derecho | 4 |
| **FFyB** | Facultad de Farmacia y Bioquímica | 8 |
| **FFyL** | Facultad de Filosofía y Letras | 23 |
| **FIUBA** | Facultad de Ingeniería | 13 |
| **FMED** | Facultad de Medicina | 17 |
| **FODO** | Facultad de Odontología | 1 |
| **FSOC** | Facultad de Ciencias Sociales | 10 |
| **FVET** | Facultad de Ciencias Veterinarias | 2 |
| **PSI** | Facultad de Psicología | 4 |
| **Total** | **13 facultades** | **126 planes** |

> El detalle de cada carrera, plan, año de vigencia y observaciones particulares se encuentra en [`public/data/planes/index.json`](./public/data/planes/index.json).

---

## Tecnologías

- **React 19** + **TypeScript**
- **Vite 8** (configurado con `base: './'` para despliegue estático portable)
- **Tailwind CSS v4**
- **Lucide React** (iconografía)
- **GitHub Actions** para publicación automática en GitHub Pages

---

## Uso local

### Requisitos previos
- Node.js **20 o superior** (el workflow de despliegue usa Node 22)
- npm

### Comandos

```bash
# 1. Instalar dependencias
npm install

# 2. Levantar el servidor de desarrollo (puerto 3000)
npm run dev

# 3. Verificar tipos de TypeScript
npm run lint

# 4. Compilar para producción (genera ./dist)
npm run build

# 5. Previsualizar la compilación localmente
npm run preview
```

---

## Despliegue en GitHub Pages

El proyecto ya incluye el workflow [`.github/workflows/deploy.yml`](./.github/workflows/deploy.yml) y `base: './'` en [`vite.config.ts`](./vite.config.ts), por lo que funciona correctamente tanto en un dominio raíz como en un subdirectorio de repositorio (`https://<usuario>.github.io/<repositorio>/`).

1. Subí este repositorio a GitHub con tu rama principal llamada `main` (o `master`).
2. En el repositorio, ingresá a **Settings → Pages**.
3. En **Build and deployment → Source**, seleccioná **GitHub Actions**.
4. Cada push a `main` / `master` (o ejecución manual desde la pestaña **Actions**) compilará `./dist` y lo publicará automáticamente.

---

## Estructura del proyecto

```text
├── .github/workflows/deploy.yml   # Despliegue automático a GitHub Pages
├── public/
│   ├── favicon.svg                # Emblema original inspirado en la UBA
│   └── data/planes/
│       ├── index.json             # Catálogo maestro de facultades y planes
│       └── *.json                 # Un archivo JSON por cada plan de estudios
├── src/
│   ├── components/
│   │   ├── BackupModals.tsx       # Modales de importación y reinicio
│   │   ├── ComplementaryRequirements.tsx
│   │   ├── FloatingProgress.tsx   # Indicador flotante de avance
│   │   ├── Header.tsx             # Encabezado y navegación principal
│   │   ├── PlanSelectorBar.tsx    # Selectores de facultad/plan y modo oscuro
│   │   ├── ProgressSummary.tsx    # Tarjetas de métricas y progreso por tramo
│   │   ├── SubjectDetailDrawer.tsx# Panel lateral de detalle y correlatividades
│   │   ├── SubjectFilters.tsx     # Buscador y filtros
│   │   └── SubjectList.tsx        # Listado agrupado por tramo y ciclo
│   ├── types/curriculum.ts        # Tipos TypeScript del esquema de planes y progreso
│   ├── utils/
│   │   ├── correlatives.ts        # Motor de evaluación de correlatividades
│   │   ├── metrics.ts             # Cálculo de avance y promedios
│   │   ├── planLoader.ts          # Carga bajo demanda de catálogo y planes
│   │   └── storage.ts             # Persistencia en localStorage y respaldos JSON
│   ├── App.tsx
│   └── index.css                  # Tokens de paleta UBA y estilos base
├── index.html
├── package.json
└── vite.config.ts
```

---

## Cómo agregar o actualizar un plan de estudios

1. Creá o editá el archivo correspondiente en `public/data/planes/<facultad>-<carrera>-<anio>.json` respetando el tipo `CurriculumPlan` definido en [`src/types/curriculum.ts`](./src/types/curriculum.ts):

```json
{
  "schemaVersion": 1,
  "id": "mi-facultad-carrera-2025",
  "facultad": "Facultad de Ejemplo",
  "facultadSigla": "FEJ",
  "carrera": "Licenciatura en Ejemplo",
  "planNombre": "Plan 2025",
  "anioPlan": 2025,
  "reglaCorrelativasPorDefecto": {
    "paraCursar": "regular",
    "paraFinal": "aprobada"
  },
  "materias": [
    {
      "id": "cbc-01",
      "codigo": "CBC-01",
      "nombre": "Introducción al Pensamiento Científico",
      "tramo": "cbc",
      "ciclo": "CBC",
      "anioSugerido": 1,
      "correlativasCursar": [],
      "correlativasFinal": []
    }
  ]
}
```

2. Registrá la entrada en `public/data/planes/index.json` con el mismo `id`, `facultad`, `facultadSigla`, `carrera`, `planNombre` y `archivo`.
3. Ejecutá `npm run lint && npm run build` para verificar que todo compile sin errores.

---

## Privacidad y respaldo de datos

- La aplicación no utiliza servidores propios ni envía datos personales a terceros.
- Todo el progreso se almacena en el `localStorage` del navegador.
- Si cambiás de dispositivo o limpiás los datos del navegador, usá **Exportar respaldo** para descargar un archivo `.json` y **Importar avance** para restaurarlo cuando lo necesites.

---

## Aviso

Este es un proyecto independiente desarrollado con fines informativos y de organización personal. No es una aplicación oficial ni está afiliado a la Universidad de Buenos Aires. Algunos planes cargados pueden estar marcados como parciales o requerir revisión; verificá siempre la información vigente en el sitio oficial de cada facultad.

---

## Licencia

Distribuido bajo licencia **Apache-2.0**.

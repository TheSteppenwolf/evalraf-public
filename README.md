# evalraf: Evaluador de Resultados de Aprendizaje Faltantes
Sistemas de evaluación y análisis de resultados de aprendizaje faltantes en estudiantes para identifica planificar rutas de recuperación, facilitando el seguimiento del progreso y la toma de decisiones.

## Autor:
Sebastián Tamayo

## Versión:
Public - 1.0

## Fecha última versión:
19/05/2026

## Notas sobre el programa

La carpeta `sources` deberá contener tres archivos:

- `recovered.xlsx`: archivo con la información de estudiantes que recuperaron asignaturas, utilizando el formato académico del período `2025-02`.
- `students.xlsx`: archivo con la información de cada estudiante, las asignaturas que ha tomado y sus calificaciones.
- `requirements.json`: archivo con los requerimientos necesarios para la generación del reporte.

## Modo de uso

Para utilizar el programa, modifique el archivo `requirements.json` ubicado en la carpeta `sources`.

- `programs`: especifica qué programas académicos se considerarán para la generación del reporte.
- `actual_period`: corresponde al período académico actual.
- `periods_to_ignore`: corresponde a los períodos académicos que deben ser ignorados. Se sugiere agregar el período académico actual.
- `subjects_to_ignore`: corresponde a las asignaturas que no deben ser tomadas en cuenta. Se sugiere no modificar este valor.

El reporte generado se podrá encontrar en la carpeta `results` bajo el nombre de `rdas_report.xlsx`.

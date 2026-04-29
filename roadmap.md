# Roadmap "Security Data Pipeline"

## Fase 1: Extracción Inteligente
- Objetivo: Obtener la lista de repositorios con actividad en los últimos 30 días.

- Entregable: Una lista de URLs de clonación y metadatos (estrellas, lenguaje principal).

- Comando Sugerido: Implementar un script que use requests para filtrar por la propiedad de estrellas del repositorio (de manera descendente).

## Fase 2: Generación Masiva de SBOM
- Objetivo: Crear el inventario de software de cada repositorio clonado.

- Entregable: Un archivo .json (formato CycloneDX) por cada repositorio.

- Tip de Automatización: Usa un bucle en Bash o Python para iterar sobre las carpetas y ejecutar:

## Fase 3: Escaneo y Transformación a CSV
- Escaneo: Ejecuta Grype sobre los SBOMs y Trivy sobre el código fuente.

- Aplanamiento de Datos: Las salidas JSON son anidadas. Se necesita un script en Python que lea estos JSON y extraiga los campos clave: ID de Vulnerabilidad, Severidad, Paquete Afectado, Versión Instalada y Nombre del Repo.

- Entregable: Un archivo único llamado vulnerabilidades.csv.

## Fase 4: Análisis Cuantitativo
- Métrica de Riesgo: Se debe calcular un "Índice de Riesgo por Repo" basado en la cantidad de vulnerabilidades críticas.

- Análisis de Parches: Se debe identificar cuántas vulnerabilidades tienen una versión corregida disponible (fixed_version).

- Visualización: Se deben generar gráficos de dispersión para ver la relación entre la antigüedad del código y el número de fallos.
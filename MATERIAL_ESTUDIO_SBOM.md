# Conceptos y Herramientas: Análisis de Seguridad con SBOM

Este documento sirve como material de estudio y referencia para comprender los conceptos teóricos, las métricas de seguridad y las herramientas implementadas durante el proyecto de automatización "Security Data Pipeline".

---

## 1. Conceptos Fundamentales de Seguridad

### ¿Qué es un SBOM?
**SBOM (Software Bill of Materials)** o *Lista de Materiales de Software*, es un inventario formal y estructurado que detalla todos los componentes, librerías, dependencias y módulos que conforman una aplicación de software. 
- **¿Por qué es importante?** Al igual que en la industria alimentaria necesitas saber los ingredientes para detectar alérgenos, en el software necesitas conocer las dependencias para identificar si estás utilizando un componente con una falla de seguridad pública.
- **Formatos Estándar:** Los dos estándares más adoptados en la industria son **CycloneDX** (el que utilizamos en este proyecto, fuertemente orientado a la seguridad) y **SPDX** (respaldado por la Fundación Linux, muy enfocado también en licencias).

### Métricas y Estandarización de Fallos
Cuando un escáner analiza un SBOM, reporta los hallazgos utilizando tres estándares globales:

1. **CVE (Common Vulnerabilities and Exposures):**
   Es un diccionario público que asigna un identificador único (ej. `CVE-2021-44228`) a una vulnerabilidad específica descubierta en un software en particular (como fue el caso de Log4j).

2. **CWE (Common Weakness Enumeration):**
   A diferencia del CVE (que es un caso específico), el CWE clasifica el **tipo de debilidad** arquitectónica o de código. 
   - *Ejemplo:* CWE-79 se refiere a "Cross-Site Scripting (XSS)", independientemente del software donde ocurra. En nuestra Fase 4, graficamos los CWE para entender qué "malas prácticas" de código son las más frecuentes en la organización.

3. **CVSS (Common Vulnerability Scoring System):**
   Es un marco abierto para comunicar las características y la severidad de las vulnerabilidades. Produce una **puntuación numérica del 0.0 al 10.0**.
   - *0.1 - 3.9*: Bajo
   - *4.0 - 6.9*: Medio
   - *7.0 - 8.9*: Alto
   - *9.0 - 10.0*: Crítico
   > Utilizamos el Score CVSS en la Fase 4 para tener un índice matemático del riesgo acumulado por repositorio, lo cual es mucho más preciso que simplemente contar la cantidad de fallos.

---

## 2. Herramientas Utilizadas en el Pipeline

Durante el proyecto, construimos una arquitectura secuencial utilizando herramientas de código abierto líderes en la industria de la ciberseguridad (DevSecOps):

### A. Extracción y Orquestación (Python & GitHub API)
En lugar de clonar repositorios a mano, automatizamos la recolección de metadatos consultando la API REST de GitHub. Usamos Python (`requests` y `subprocess`) como el orquestador o "pegamento" que unió todas las fases del pipeline.

### B. Syft (Generación de SBOM)
[Syft](https://github.com/anchore/syft) es una herramienta CLI desarrollada por Anchore. Su trabajo en nuestra Fase 2 fue escanear silenciosamente el sistema de archivos de cada repositorio clonado, descubrir todas las dependencias (Gomodules, NPM, Cargo, etc.) y compilar el inventario en formato `CycloneDX JSON`.

### C. Grype (Escaneo de SBOM)
[Grype](https://github.com/anchore/grype), también de Anchore, es el "hermano" de Syft. Mientras Syft hace el inventario, Grype toma ese inventario (SBOM) y lo cruza a altísima velocidad contra múltiples bases de datos de vulnerabilidades (NVD, GitHub Advisories, etc.) para detectar qué componentes del inventario son vulnerables.

### D. Trivy (Escaneo Universal)
[Trivy](https://github.com/aquasecurity/trivy) es desarrollado por Aqua Security. Es un escáner integral que no solo puede leer SBOMs, sino que escanea directamente sistemas de archivos, imágenes de contenedores y repositorios Git. Lo utilizamos de manera complementaria en la Fase 3 para garantizar que ninguna vulnerabilidad se escapara, comparando sus resultados con los de Grype.

### E. Jupyter, Pandas y Seaborn (Análisis de Datos)
Una vez extraídos los datos JSON anidados a un CSV tabular, usamos **Pandas** para la manipulación y limpieza de datos (transformaciones, sumatorias, conteos lógicos para los parches). **Seaborn** y **Matplotlib** fueron los motores gráficos encargados de convertir filas de datos en visualizaciones comprensibles para la toma de decisiones gerenciales.

---

## 3. Resumen del Flujo de Trabajo (Pipeline)

El diseño del proyecto siguió una metodología ETL (Extract, Transform, Load) enfocada en seguridad:

1. **Fase 1 (Inteligencia):** Filtrado de ruido. Solo analizamos repositorios vivos (activos en los últimos 30 días) ordenados por relevancia (estrellas).
2. **Fase 2 (Inventario):** Radiografía del software. Nadie puede proteger lo que no sabe que tiene. Generación masiva de SBOMs.
3. **Fase 3 (Escaneo y Normalización):** Ejecución de motores de ciberseguridad. Aplanamiento de estructuras complejas (JSON) a estructuras analíticas (CSV), extrayendo métricas valiosas como CVSS y estado de parches.
4. **Fase 4 (Inteligencia de Negocio):** Visualización de datos cualitativos (Tipos de fallos / CWE) y cuantitativos (Riesgo acumulado, tasas de remediación y correlación temporal con Git).

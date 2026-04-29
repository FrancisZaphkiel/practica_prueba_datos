import os
import nbformat as nbf

def create_notebook():
    """
    Funcion: Genera el Jupyter Notebook para la Fase 4.
    Metodo: Construye dinamicamente el archivo .ipynb inyectando el codigo para el analisis
    cuantitativo y cualitativo usando pandas, seaborn y matplotlib.
    """
    nb = nbf.v4.new_notebook()
    
    # Celda 1: Markdown Titulo
    cell_1 = nbf.v4.new_markdown_cell("# Fase 4: Análisis Cuantitativo y Cualitativo de Vulnerabilidades - Ory\nEn este notebook analizaremos el dataset `vulnerabilidades.csv` que contiene el score CVSS, el tipo de vulnerabilidad (CWE) y el estado de los parches.")
    
    # Celda 2: Imports y Carga de Datos
    code_2 = """import os
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import subprocess
from datetime import datetime

# Configuracion visual
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

base_dir = "../"
csv_path = os.path.join(base_dir, "vulnerabilidades.csv")
clone_dir = os.path.join(base_dir, "cloned_repos")

# Carga de datos
df = pd.read_csv(csv_path)

# Limpieza inicial
# Convertir Score_CVSS a numerico, los 'N/A' se vuelven NaN
df['Score_CVSS'] = pd.to_numeric(df['Score_CVSS'], errors='coerce')

df.head()"""
    cell_2 = nbf.v4.new_code_cell(code_2)
    
    # Celda 3: Indice de Riesgo Cuantitativo
    cell_3 = nbf.v4.new_markdown_cell("## 1. Índice de Riesgo por Repositorio\nSe calcula utilizando la sumatoria del **Score CVSS** para tener una métrica matemática de riesgo.")
    code_3 = """riesgo_por_repo = df.groupby('Repo')['Score_CVSS'].sum().reset_index()
riesgo_por_repo = riesgo_por_repo.sort_values(by='Score_CVSS', ascending=False)

top_10_riesgo = riesgo_por_repo.head(10)

plt.figure(figsize=(12, 6))
sns.barplot(data=top_10_riesgo, x='Score_CVSS', y='Repo', hue='Repo', palette='Reds_r', legend=False)
plt.title('Top 10 Repositorios por Índice de Riesgo Acumulado (CVSS)')
plt.xlabel('Sumatoria de Score CVSS')
plt.ylabel('Repositorio')
plt.show()"""
    cell_4 = nbf.v4.new_code_cell(code_3)
    
    # Celda 5: Analisis Cualitativo (CWE)
    cell_5 = nbf.v4.new_markdown_cell("## 2. Análisis Cualitativo: Tipos de Vulnerabilidades\nAnalizamos cuáles son las debilidades (CWE) más comunes encontradas en la organización.")
    code_5 = """df_cwe = df[df['CWE_ID'] != 'N/A']
top_cwes = df_cwe['CWE_ID'].value_counts().head(10).reset_index()
top_cwes.columns = ['CWE_ID', 'Frecuencia']

plt.figure(figsize=(12, 6))
sns.barplot(data=top_cwes, x='Frecuencia', y='CWE_ID', hue='CWE_ID', palette='viridis', legend=False)
plt.title('Top 10 Tipos de Vulnerabilidades (CWE) Más Frecuentes')
plt.xlabel('Cantidad de Ocurrencias')
plt.ylabel('CWE ID')
plt.show()"""
    cell_6 = nbf.v4.new_code_cell(code_5)

    # Celda 7: Analisis de Parches
    cell_7 = nbf.v4.new_markdown_cell("## 3. Estado de Parches (Remediación)\nProporción de vulnerabilidades que ya cuentan con una versión corregida (`Version_Corregida != N/A`).")
    code_7 = """df['Tiene_Parche'] = df['Version_Corregida'] != 'N/A'
parches_counts = df['Tiene_Parche'].value_counts()

# Generar explode dinamico segun los valores detectados (para evitar ValueError)
dynamic_explode = [0.05] + [0] * (len(parches_counts) - 1)
dynamic_colors = ['#2ecc71', '#e74c3c'][:len(parches_counts)]

plt.figure(figsize=(6, 6))
plt.pie(parches_counts, labels=['Con Parche' if val else 'Sin Parche' for val in parches_counts.index], 
        autopct='%1.1f%%', colors=dynamic_colors, startangle=90, explode=dynamic_explode)
plt.title('Proporción de Vulnerabilidades con Parche Disponible')
plt.show()"""
    cell_8 = nbf.v4.new_code_cell(code_7)
    
    # Celda 9: Antiguedad vs Fallos
    cell_9 = nbf.v4.new_markdown_cell("## 4. Antigüedad del Código vs Cantidad de Fallos\nExtraemos la fecha del primer commit de cada repositorio para calcular su antigüedad en días.")
    code_9 = """repos = df['Repo'].unique()
edades = []
fallos = []

for repo in repos:
    repo_path = os.path.join(clone_dir, repo)
    if os.path.exists(repo_path):
        try:
            # Obtener el timestamp del primer commit
            cmd = f"git -C {repo_path} log --reverse --format=%ct | head -n 1"
            result = subprocess.check_output(cmd, shell=True, text=True).strip()
            if result:
                primer_commit = datetime.fromtimestamp(int(result))
                dias_antiguedad = (datetime.now() - primer_commit).days
                
                num_fallos = len(df[df['Repo'] == repo])
                edades.append(dias_antiguedad)
                fallos.append(num_fallos)
        except Exception:
            pass

plot_df = pd.DataFrame({'Dias_Antiguedad': edades, 'Numero_Fallos': fallos})

plt.figure(figsize=(10, 6))
sns.scatterplot(data=plot_df, x='Dias_Antiguedad', y='Numero_Fallos', s=100, color='crimson', alpha=0.7)
sns.regplot(data=plot_df, x='Dias_Antiguedad', y='Numero_Fallos', scatter=False, color='blue', line_kws={"linestyle":"--"})
plt.title('Relación entre Antigüedad del Repositorio y Número de Vulnerabilidades')
plt.xlabel('Antigüedad del Repositorio (Días)')
plt.ylabel('Cantidad Total de Fallos')
plt.grid(True, linestyle='--', alpha=0.6)
plt.show()"""
    cell_10 = nbf.v4.new_code_cell(code_9)
    
    nb.cells = [cell_1, cell_2, cell_3, cell_4, cell_5, cell_6, cell_7, cell_8, cell_9, cell_10]
    
    notebook_dir = os.path.dirname(__file__)
    os.makedirs(notebook_dir, exist_ok=True)
    notebook_path = os.path.join(notebook_dir, "analisis_vulnerabilidades.ipynb")
    
    with open(notebook_path, 'w', encoding='utf-8') as f:
        nbf.write(nb, f)
        
    print(f"Generacion exitosa. Ejecuta Jupyter Notebook para abrir: {notebook_path}")

if __name__ == "__main__":
    create_notebook()

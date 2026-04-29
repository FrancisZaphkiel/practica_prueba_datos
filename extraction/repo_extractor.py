import os
import json
import requests
from datetime import datetime, timedelta, timezone

def fetch_ory_repositories():
    """
    Funcion: Obtiene los repositorios de la organizacion Ory.
    Metodo: Realiza peticiones paginadas a la API REST de GitHub usando la libreria requests.
    Maneja la cabecera de autorizacion si existe un token en las variables de entorno para evitar limites de tasa.
    """
    org_name = "ory"
    url = f"https://api.github.com/orgs/{org_name}/repos"
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    github_token = os.environ.get("GITHUB_TOKEN")
    if github_token:
        headers["Authorization"] = f"Bearer {github_token}"

    repos = []
    page = 1
    
    while True:
        params = {"per_page": 100, "page": page}
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        if not data:
            break
            
        repos.extend(data)
        page += 1
        
    return repos

def filter_and_extract_data(repos):
    """
    Funcion: Filtra repositorios inactivos y extrae metadatos especificos.
    Metodo: Calcula la fecha limite (30 dias atras). Itera sobre la lista de repositorios, 
    parsea la fecha 'pushed_at' y conserva solo aquellos modificados recientemente. 
    Luego, mapea los datos requeridos (clone_url, stars, language) y los ordena por estrellas.
    """
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    filtered_data = []
    
    for repo in repos:
        pushed_at_str = repo.get("pushed_at")
        if not pushed_at_str:
            continue
            
        # Parseo de fecha formato ISO 8601
        pushed_at = datetime.strptime(pushed_at_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        
        if pushed_at >= thirty_days_ago:
            repo_info = {
                "name": repo.get("name"),
                "clone_url": repo.get("clone_url"),
                "stars": repo.get("stargazers_count", 0),
                "language": repo.get("language")
            }
            filtered_data.append(repo_info)
            
    # Ordenamiento descendente por cantidad de estrellas
    filtered_data.sort(key=lambda x: x["stars"], reverse=True)
    return filtered_data

def save_output(data):
    """
    Funcion: Guarda los resultados en un archivo JSON.
    Metodo: Escribe la lista de diccionarios en un archivo llamado 'repos_activos.json' 
    en el directorio raiz del proyecto para su posterior uso en la Fase 2.
    """
    output_path = os.path.join(os.path.dirname(__file__), "..", "repos_activos.json")
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

def main():
    """
    Funcion: Orquesta la ejecucion del script de extraccion.
    Metodo: Llama secuencialmente a las funciones de obtencion, filtrado y guardado.
    Imprime un resumen de los resultados en la consola.
    """
    print("Iniciando extraccion de repositorios de Ory...")
    try:
        all_repos = fetch_ory_repositories()
        print(f"Se encontraron {len(all_repos)} repositorios en total.")
        
        active_repos = filter_and_extract_data(all_repos)
        print(f"Se filtraron {len(active_repos)} repositorios con actividad en los ultimos 30 dias.")
        
        save_output(active_repos)
        print("Datos guardados exitosamente en repos_activos.json en la raiz del proyecto.")
        
    except Exception as e:
        print(f"Error durante la extraccion: {str(e)}")

if __name__ == "__main__":
    main()

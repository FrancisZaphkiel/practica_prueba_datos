import os
import json
import subprocess

def load_repositories(file_path):
    """
    Funcion: Lee la lista de repositorios en formato JSON.
    Metodo: Abre el archivo y retorna la lista de diccionarios.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def generate_sboms(repos, clone_dir, sbom_dir):
    """
    Funcion: Clona los repositorios y genera sus respectivos SBOMs.
    Metodo: Itera sobre cada repositorio. Utiliza subprocess para clonar el repositorio 
    y luego invoca la herramienta de consola syft para generar el SBOM en formato CycloneDX JSON.
    """
    for repo in repos:
        name = repo.get("name")
        clone_url = repo.get("clone_url")
        
        repo_path = os.path.join(clone_dir, name)
        sbom_path = os.path.join(sbom_dir, f"{name}_sbom.json")
        
        # 1. Clonacion del repositorio
        if not os.path.exists(repo_path):
            print(f"Clonando {name}...")
            subprocess.run(["git", "clone", "--depth", "1", clone_url, repo_path], check=True)
        else:
            print(f"El repositorio {name} ya esta clonado.")

        # 2. Generacion del SBOM
        print(f"Generando SBOM para {name}...")
        try:
            subprocess.run([
                "syft", 
                f"dir:{repo_path}", 
                "-o", f"cyclonedx-json={sbom_path}"
            ], check=True, stdout=subprocess.DEVNULL)
            
            print(f"SBOM generado en: {sbom_path}")
        except subprocess.CalledProcessError as e:
            print(f"Error generando SBOM para {name}: {e}")
        print("-" * 40)

def main():
    """
    Funcion: Orquesta la preparacion de directorios y la ejecucion masiva.
    Metodo: Verifica las rutas relativas, crea las carpetas necesarias si no existen 
    y lanza el proceso principal.
    """
    base_dir = os.path.join(os.path.dirname(__file__), "..")
    repos_file = os.path.join(base_dir, "repos_activos.json")
    
    clone_dir = os.path.join(base_dir, "cloned_repos")
    sbom_dir = os.path.join(base_dir, "sboms")
    
    os.makedirs(clone_dir, exist_ok=True)
    os.makedirs(sbom_dir, exist_ok=True)
    
    if not os.path.exists(repos_file):
        print("No se encontro el archivo repos_activos.json.")
        return
        
    repos = load_repositories(repos_file)
    print(f"Iniciando procesamiento de {len(repos)} repositorios...")
    generate_sboms(repos, clone_dir, sbom_dir)
    print("Generación completada.")

if __name__ == "__main__":
    main()

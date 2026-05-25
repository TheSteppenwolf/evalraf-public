####################################################
#
# Punto de entrada principal para la aplicación. 
#
####################################################

# Librerías y módulos necesarios
from pathlib import Path
import evaluator

# Crea carpetas requeridas si no existen
BASE_DIR = Path(__file__).resolve().parent
results_dir = BASE_DIR / "results"
tests_dir = BASE_DIR / "tests"
results_dir.mkdir(parents=True, exist_ok=True)
tests_dir.mkdir(parents=True, exist_ok=True)

# Dirección de archivos
students_path = Path("sources/students.xlsx")
requirements_path = Path("sources/requirements.json")
recovered_path = Path("sources/recovered.xlsx")

# Verificación de la existencia de los archivos
if not students_path.exists():
    print(f"Error: El archivo {students_path} no existe.")
if not requirements_path.exists():
    print(f"Error: El archivo {requirements_path} no existe.")
if not recovered_path.exists():
    print(f"Error: El archivo {recovered_path} no existe.")

# Proceso principal 
if __name__ == "__main__" and students_path.exists() and requirements_path.exists() and recovered_path.exists():           
    students_df = evaluator.evaluate(students_path, requirements_path, recovered_path)
import json
import numpy as np
import pandas as pd

def collect_approved(recovered_path):
    """Obtiene los datos que corresponden a RDAs recuperados."""
    # Se obtienen los datos
    recovered_df = pd.read_excel(recovered_path, index_col=0)

    # Se modifica el header del dataframe
    recovered_df.columns = recovered_df.iloc[4]
    recovered_df = recovered_df.iloc[5:].reset_index(drop=True)
    
    # Se estandrizan los nombres
    rename_dict = {           
        "titulo_curso": "Asignatura",
        "Resultado de Aprendizaje RDA a recuperar": "RDA Faltante",
        "Recuperación SI/NO": "Recupera"
    }
    recovered_df = recovered_df.rename(columns=rename_dict)    

    # Se seleccionan variables de interés
    recovered_df = recovered_df[["ID Banner", "Asignatura", "RDA Faltante", "Recupera"]]

    return recovered_df

def collect_data(students_path, requirements):
    """Obtiene datos de todos los estudiantes."""
    # Se obtienen los datos y se preparan
    students_df = pd.read_excel(students_path)
    students_df = prepare_data(students_df, requirements)

    # Se realizan o permiten pruebas de validación
    # test_results(students_df)    

    return students_df

def create_preparation_variables(students_df):
    """Crea variables requeridas para la preparación de dataframes."""
    # Se calculo manualmente el estado de aprobación
    students_df["Aprobada"] = np.where(
        students_df[["RDA1", "RDA2", "RDA3"]].eq("D").sum(axis=1) >= 2,
        "NO APROBADA",
        "APROBADA"
    )

    # Se identifican registros vacíos y tratados por políticas institucionales
    students_df["Vacía"] = np.where(
        students_df[["RDA1", "RDA2", "RDA3"]].isna().all(axis=1),
        "VACÍA",
        "NO VACÍA"
    )
    
def prepare_data(students_df, requirements):
    """Prepara el dataframe de estudiantes para su posterior análisis."""
    rename_dict = {
        "cedula_pasaporte_estudiante": "Cédula",
        "id_banner_estudiante": "ID Banner",        
        "apellidos_estudiante": "Apellidos",
        "nombres_estudiante": "Nombres",
        "correo_predefinido_estudiante": "Correo",
        "cod_programa_estudiante": "Código Programa",
        "desc_program_estudiante": "Programa",
        "NIVEL": "Nivel", 
        "codigo_periodo": "Código Periodo",
        "desc_periodo": "Periodo",        
        "numero_curso": "Código Asignatura",
        "NRC": "NRC",
        "titulo_curso": "Asignatura",
        "TIPO": "Tipo Asignatura",        
        "RDA_1": "RDA1",
        "RDA_2": "RDA2",
        "RDA_3": "RDA3",
        "DESC_CALIFICACION": "Estado",
    }
    students_df = students_df.rename(columns=rename_dict)    
    students_df = students_df[[col for col in rename_dict.values()]]

    # Se seleccionan las carreras de interés
    programs = requirements["programs"]
    if programs:
        students_df = students_df[students_df["Código Programa"].isin(programs)]

    # Se descartan asignaturas no requeridas
    subjects_to_ignore = requirements["subjects_to_ignore"]
    if subjects_to_ignore:
        students_df = students_df[~students_df["Código Asignatura"].isin(subjects_to_ignore)] 

    # Se descartan Asignaturas Prácticas
    students_df = students_df[students_df["Tipo Asignatura"] != "PRA"]
    students_df.drop(columns=["Tipo Asignatura"], inplace=True)

    # Se identifican a estudiantes inscritos en el periodo actual
    actual_period = requirements["actual_period"]    
    enrolled_students = students_df[students_df["Código Periodo"] == actual_period]["ID Banner"].unique()  
    students_df["Matriculado"] = students_df["ID Banner"].isin(enrolled_students)
    students_df["Matriculado"] = students_df["Matriculado"].replace(True, "Sí")
    students_df["Matriculado"] = students_df["Matriculado"].replace(False, "No")

    # Se descartan periodos no requeridos
    periods_to_ignore = requirements["periods_to_ignore"]
    if periods_to_ignore: 
        students_df = students_df[~students_df["Código Periodo"].isin(periods_to_ignore)]

    # Se crean variables especiales
    create_preparation_variables(students_df)    

    # Se descartan registros incompletos o innecesarios por políticas institucionales
    students_df = students_df[~(students_df["Estado"] == " ")]   
    students_df = students_df[~(students_df["Vacía"] == "VACÍA")] 
    students_df.drop(columns=["Vacía"], inplace=True)    

    return students_df

def read_requirements(requirements_path):
    """Devuelve un diccionario con los requerimientos del programa."""
    # Se obtienen los requisitos propuestos
    with open(requirements_path, "r", encoding="utf-8") as f:
        requirements = json.load(f)
    return requirements

def test_results(df):
    """Prueba dataframes para evaluar su proceso de preparación."""
    df.to_excel("tests/test.xlsx", index=False)
    print(df.head())
    print(df["Código Programa"].unique())
    print(df["Código Periodo"].unique())
    print(df.shape)
    print(len(df["ID Banner"].unique()))
import processor

def create_report(students_df):
    """Genera el reporte de estudiantes con RDAs pendientes por recuperar.

    Args:
        students_df (DataFrame): DataFrame con los datos de los estudiantes.        
    
    Returns:
        None
    """
    # Se organiza la información
    students_df["apellidos_sort"] = students_df["Apellidos"].apply(
        lambda x: x.lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
    )
    students_df.sort_values(by=["Asignatura", "Programa", "apellidos_sort"], ascending=True, inplace=True)
    students_df.drop(columns=["apellidos_sort"], inplace=True)

    # Se descartan variables innecesarias
    columns = ["Nivel", "Código Asignatura", "RDA1", "RDA2", "RDA3"]
    students_df.drop(columns=columns, inplace=True)

    # Se genera el reporte
    students_df.to_excel("results/rdas_report.xlsx", index=False)

def drop_failed_subjects(students_df):
    """Elimina los registros cuyas asignaturas han sido reprobadas.

    Args:
        students_df (DataFrame): DataFrame con los datos de los estudiantes.        
    
    Returns:
        DataFrame: DataFrame con los datos de los estudiantes filtrados por aquellas asignaturas
        marcadas como aprobadas.
    """
    # Se identifica si lo registrado por el reporte corresponde al calculo manual
    error_cases = students_df[~(students_df["Estado"] == students_df["Aprobada"])]["ID Banner"].unique()
    if error_cases:
        print("Hay registros que deben revisarse: ")
        print(error_cases)
        return None, False
    else:
        students_df = students_df[students_df["Aprobada"] == "APROBADA"]
        students_df.drop(columns=["Estado", "Aprobada"], inplace=True)
        return students_df, True 
    
def evaluate(students_path, requirements_path, recovered_path):
    """Gestiona la evaluación de RDAs pendientes por aprobar.

    Args:
        students_path (Path): Ruta al archivo Excel con los datos de los estudiantes.
        requirements_path (Path): Ruta al archivo Json con los requerimientos del programa.
        recovered_path (Path): Ruta al archivo Excel con un reporte de RDAs recuperados.
    
    Returns:
        None
    """
    # Obtiene datos para la evaluación
    requirements = processor.read_requirements(requirements_path) 
    students_df = processor.collect_data(students_path, requirements)
    recovered_df = processor.collect_approved(recovered_path)     

    # Genera un reporte de estudiantes con RDAs pendientes    
    evaluate_rdas(students_df, recovered_df)
    print("Reporte de RDAs faltantes creado en /results/rdas_report.xlsx.")

def evaluate_rdas(students_df, recovered_df):
    """Evalúa los RDAs pendientes por recuperar de estudiantes y genera un reporte en un archivo
    Excel.

    Args:
        students_df (DataFrame): DataFrame con los datos de los estudiantes.
        recovered_df (DataFrame): DataFrame con los datos de los RDAs recuperados.
    
    Returns:
        None
    """
    # Intenta eliminar asignaturas reprobadas
    students_df, status = drop_failed_subjects(students_df)
    if not status:
        print("Revisar eliminación de asignaturas reprobadas.")        
    
    # Descarta asignaturas sin RDAs reprobados
    students_df = remove_all_approved(students_df)

    # Identifica RDAs faltantes
    students_df = identify_missing_rdas(students_df)

    # Descarta estudiantes que ya recuperaron su RDA Faltante
    students_df = remove_recovered(students_df, recovered_df)

    # Crea el reporte de RDAs faltantes
    create_report(students_df)

def identify_missing_rdas(students_df):
    """Identifica el RDA faltante de cada estudiante.

    Args:
        students_df (DataFrame): DataFrame con los datos de los estudiantes.        
    
    Returns:
        DataFrame: DataFrame con los datos de los estudiantes identificando su RDA faltante.
    """    
    students_df.loc[students_df["RDA1"].eq("D"), "RDA Faltante"] = "RDA 1"
    students_df.loc[students_df["RDA2"].eq("D"), "RDA Faltante"] = "RDA 2"
    students_df.loc[students_df["RDA3"].eq("D"), "RDA Faltante"] = "RDA 3"    
    return students_df 

def remove_all_approved(students_df):
    """Elimina los registros que tienen aprobados todos sus RDAs.

    Args:
        students_df (DataFrame): DataFrame con los datos de los estudiantes.        
    
    Returns:
        DataFrame: DataFrame con los datos de los estudiantes filtrados por aquellos que tienen
        pendientes RDAs.
    """
    columns = ["RDA1", "RDA2", "RDA3"]
    condition = students_df[columns].eq("D").any(axis=1)
    students_df = students_df.loc[condition]
    return students_df

def remove_recovered(students_df, recovered_df):
    """Elimina los registros cuyos RDAs faltantes ya han sido recuperados.

    Args:
        students_df (DataFrame): DataFrame con los datos de los estudiantes.  
        recovered_df (DataFrame): DataFrame con los datos de los RDAs recuperados. 
    
    Returns:
        DataFrame: DataFrame con los datos de los estudiantes excluyendo a RDAs que ya 
        han sido recuperados.
    """
    # Normalizamos los valores de las columnas que se fusionarán
    keys = ["ID Banner", "Asignatura", "RDA Faltante"]
    for df in [students_df, recovered_df]:
        for col in keys:
            df[col] = df[col].astype(str).str.strip()

    # Se unen los dataframes para identifciar RDAs recuperados
    students_df = students_df.merge(recovered_df, on=["ID Banner", "Asignatura", "RDA Faltante"], how="left")

    # Se descartan los RDAs recuperados
    students_df = students_df[students_df["Recupera"] != "Sí"]
    students_df.drop(columns=["Recupera"], inplace=True)

    return students_df
# Importaciones
from asyncio import sleep
import time as tm
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import os
import sys

from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

def animate_dots(text, cycles=2, max_dots=3, delay=1.0):
    """
    Muestra una animación en la misma línea del tipo:
    'Analizando la data.' → '..' → '...' → (se reinicia) → '.' ...
    - cycles: cuántas veces recorre 1..max_dots
    - max_dots: cantidad máxima de puntos antes de reiniciar
    - delay: tiempo (segundos) entre cada paso
    """
    base = text
    for c in range(cycles * max_dots):
        dots = '.' * ((c % max_dots) + 1)
        # Sobrescribe la línea actual
        sys.stdout.write('\r' + f"{base}{dots}{' ' * (max_dots - (c % max_dots) - 1)}")
        sys.stdout.flush()
        tm.sleep(delay)
    # Limpia la línea y deja un mensaje final
    sys.stdout.write('\r' + ' ' * (len(base) + max_dots) + '\r')
    sys.stdout.flush()
    print(f"{base}... listo ✅")

# Set the path to the file you'd like to load
file_path = "Alzheimer_Disease_Healthy_Aging_Data.csv"

# Verifica si el archivo existe antes de intentar leerlo
if not os.path.exists(file_path):
    print(f"Error: No se encontró el archivo en la ruta: {file_path}")
    sys.exit()

df = pd.read_csv(file_path)
animate_dots("Analizando la data", cycles=2, max_dots=3, delay=1.0)
pd.DataFrame(df)
num_columnas = df.shape[1]  # cantidad total de columnas
cleanData = df.dropna(thresh=num_columnas - 2).reset_index(drop=True)
cleanData['Gender'] = cleanData['Gender'].fillna('Genero no indentificado')
cleanData['Age'] = cleanData['Age'].fillna('Edad desconocida')

#Renonbrar las columnas
df_renamed = cleanData
cleanData.rename(columns={
    'RowId': 'id',
    'YearStart': 'year_start',
    'YearEnd': 'year_end',
    'LocationAbbr': 'loc_abbr',
    'LocationDesc': 'location',
    'Class': 'category',
    'Topic': 'topic',
    'Question': 'question',
    'Low_Confidence_Limit': 'low_conf',
    'High_Confidence_Limit': 'high_conf',
    'Data_Value_Type': 'value_type',
    'Data_Value': 'value',
    'Age': 'age',
    'Gender': 'gender',
    'Ethnicity': 'ethnicity',
    'Geolocation': 'geolocation'
}, inplace=True)
# df_renamed # Eliminada para evitar impresión no deseada

#Eliminando
df_renamed.drop(columns=['loc_abbr', 'year_end'], inplace=True)
df_renamed.drop_duplicates(inplace=True)
df_renamed = df_renamed[df_renamed['value_type'] != 'Mean'].copy()
df_renamed['ethnicity'] = df_renamed['ethnicity'].fillna('etnia no indentificado')
df_renamed['geolocation'] = df_renamed['geolocation'].fillna('geolocalisacion no indentificado')

# df_renamed # Eliminada para evitar impresión no deseada


df_renamed['year_start'] = pd.to_datetime(df_renamed['year_start'], format='%Y')
df_renamed['value'] = pd.to_numeric(df_renamed['value'], errors='coerce')
df_renamed['low_conf'] = pd.to_numeric(df_renamed['low_conf'], errors='coerce')
df_renamed['high_conf'] = pd.to_numeric(df_renamed['high_conf'], errors='coerce')

# print(f"\nDespués de la transformación: {df_renamed.info()}")

df_renamed['Data_Value'] = df_renamed['value']
df_renamed['year'] = df_renamed['year_start'].dt.year # Necesario para la visualización por año

# Diccionario con las coordenadas de ejemplo (latitud, longitud) para algunos estados
location_coordinates = {
    "Alabama": (32.806671, -86.791130),
    "Alaska": (61.370716, -149.493686),
    "Arizona": (33.729759, -111.431221),
    "Arkansas": (34.969704, -92.373123),
    "California": (36.116203, -119.681564),
    "Colorado": (39.059811, -105.311104),
    "Connecticut": (41.597782, -72.755374),
    "Delaware": (39.318520, -75.503417),
    "Florida": (27.766279, -81.686783),
    "Georgia": (33.040619, -83.643074),
    "Hawaii": (20.0, -157.5),
    "Idaho": (44.299782, -114.742041),
    "Illinois": (40.673973, -89.398528),
    "Indiana": (39.849426, -86.258277),
    "Iowa": (42.011539, -93.210526),
    "Kansas": (38.5, -98.5),
    "Kentucky": (37.839333, -84.270019),
    "Louisiana": (30.984298, -91.962331),
    "Maine": (45.367584, -68.972168),
    "Maryland": (39.045753, -76.641273),
    "Massachusetts": (42.062984, -71.718067),
    "Michigan": (44.873295, -82.774900),
    "Minnesota": (45.766229, -94.685899),
    "Mississippi": (32.741646, -89.678696),
    "Missouri": (38.485121, -92.203058),
    "Montana": (46.921929, -110.454353),
    "Nebraska": (41.125370, -98.268082),
    "Nevada": (39.876022, -117.227702),
    "New Hampshire": (43.193852, -71.572395),
    "New Jersey": (40.298904, -74.521011),
    "New Mexico": (34.225978, -106.478156),
    "New York": (40.712776, -74.005974),
    "North Carolina": (35.630066, -79.806419),
    "North Dakota": (47.528912, -99.784012),
    "Ohio": (40.388783, -82.764915),
    "Oklahoma": (35.565342, -96.928917),
    "Oregon": (44.299782, -120.545339),
    "Pennsylvania": (40.590752, -77.209755),
    "Rhode Island": (41.680893, -71.511780),
    "South Carolina": (33.819209, -80.906559),
    "South Dakota": (44.299782, -99.438828),
    "Tennessee": (35.746845, -86.622619),
    "Texas": (31.054487, -97.563461),
    "Utah": (40.150032, -111.862434),
    "Vermont": (44.045876, -72.710686),
    "Virginia": (38.003385, -79.458786),
    "Washington": (47.731157, -120.598465),
    "West Virginia": (38.598203, -80.454903),
    "Wisconsin": (43.784440, -88.787868),
    "Wyoming": (42.755966, -107.302490)
}

# Asegúrate de que 'LocationDesc' sea de tipo string
df_renamed['location'] = df_renamed['location'].astype(str)

# Función para obtener coordenadas de acuerdo a 'LocationDesc'
def get_coordinates(location):
    return location_coordinates.get(location, (None, None)) # Devuelve (None, None) si no encuentra el lugar

# Crear una nueva columna 'Coordinates' en el DataFrame con las coordenadas geográficas
df_renamed['Coordinates'] = df_renamed['location'].apply(get_coordinates)


TOPIC_FILTER = "Need assistance with day-to-day activities because of subjective cognitive decline or memory loss"

def visualize_age_gender_pie(df):
    """Genera un gráfico circular de distribución de datos por género y edad (Tu original)."""
    data = df.head(10000).copy()
    data['gender'] = data['gender'].astype(str)
    # Agrupa los datos por "Age" y suma los valores de "Data_Value"
    age_group = data.groupby(['gender', 'age'])['value'].sum()

    if age_group.empty:
        print("No hay datos de edad/género para visualizar.")
        return None

    # Crear gráfico circular (pie chart)
    fig = plt.figure(figsize=(10, 10))
    plt.pie(age_group, labels=age_group.index, autopct='%1.1f%%', startangle=140,
            wedgeprops={'edgecolor': 'black'}, textprops={'fontsize': 8})

    # Título
    plt.title('Distribución de Datos por Género y Rango de Edad', fontsize=16)
    plt.tight_layout()
    return fig

def visualize_location_bar(df):
    """Genera un gráfico de barras para la distribución del topic por ubicación (Tu original)."""
    # Filtrar los datos para incluir solo aquellos que correspondan a la enfermedad específica
    filtered_data = df[df['topic'] == TOPIC_FILTER]

    # Agrupar por 'LocationDesc' (país o estado) y contar cuántos registros existen para esa enfermedad
    disease_count = filtered_data.groupby('location').size().reset_index(name='Count')

    # Crear gráfico de barras
    fig = plt.figure(figsize=(12, 8))

    # Graficar la cantidad de la enfermedad por país/estado
    plt.bar(disease_count['location'], disease_count['Count'], color='skyblue')

    # Etiquetas y título
    plt.xlabel('País o Estado')
    plt.ylabel('Cantidad de Registros')
    plt.title('Distribución del alzheimer por País/Estado')

    # Rotar las etiquetas del eje X para mejorar la legibilidad
    plt.xticks(rotation=90, ha='right')

    # Ajustar el layout para que las etiquetas no se corten
    plt.tight_layout()
    return fig

def visualize_ethnicity_bar(df):
    """Genera un gráfico de barras para la distribución por etnia (Tu original)."""
    # Filtrar los datos para incluir solo aquellos que correspondan a la enfermedad específica
    filtered_data = df[df['topic'] == TOPIC_FILTER]

    # Agrupar por 'ethnicity' y contar cuántos registros existen para esa enfermedad
    disease_count = filtered_data.groupby('ethnicity').size().reset_index(name='Count')

    # Crear gráfico de barras
    fig = plt.figure(figsize=(12, 8))

    # Graficar la cantidad de la enfermedad por país/estado
    plt.bar(disease_count['ethnicity'], disease_count['Count'], color='skyblue')

    # Etiquetas y título
    plt.xlabel('Etnia')
    plt.ylabel('Cantidad de Registros')
    plt.title('Distribución del alzheimer por Etnia')

    # Rotar las etiquetas del eje X para mejorar la legibilidad
    plt.xticks(rotation=90, ha='right')

    # Ajustar el layout para que las etiquetas no se corten
    plt.tight_layout()
    return fig

def visualize_timeline(df):
    """Genera un gráfico de línea de la cantidad de registros por año (Tu original)."""
    
    # Agrupar por año y contar los registros
    years_data = df.groupby('year').size().reset_index(name="count")

    # Crear el gráfico de línea
    fig = plt.figure(figsize=(10, 6)) # Establecer el tamaño del gráfico
    plt.plot(years_data['year'], years_data['count'], marker='o', linestyle='-', color='b')

    # Títulos y etiquetas
    plt.title('Cantidad de Registros por Año', fontsize=16)
    plt.xlabel('Año', fontsize=12)
    plt.ylabel('Cantidad de Registros', fontsize=12)

    # Mostrar el gráfico
    plt.grid(True)
    return fig


def visualize_geography_map(df):
    """Genera un mapa interactivo de Plotly para la distribución geográfica."""
    # Filtrar los datos para incluir solo aquellos que correspondan a la enfermedad específica
    filtered_data = df[df['topic'] == TOPIC_FILTER]

    # Agrupar por 'LocationDesc' (país o estado) y contar cuántos registros existen para esa enfermedad
    disease_count = filtered_data.groupby('location').size().reset_index(name='Count')

    # Crear el DataFrame para Plotly con las coordenadas
    df_map = disease_count.dropna(subset=['location']).copy()
    df_map['Lat'] = df_map['location'].apply(lambda x: get_coordinates(x)[0])
    df_map['Lon'] = df_map['location'].apply(lambda x: get_coordinates(x)[1])
    df_map.dropna(subset=['Lat', 'Lon'], inplace=True)

    if df_map.empty:
        print("No hay datos con coordenadas válidas para la visualización geográfica.")
        return None

    # Crear el gráfico con Plotly
    fig = px.scatter_mapbox(df_map, lat='Lat', lon='Lon', size='Count',
                            color='Count', hover_name='location',
                            mapbox_style='carto-positron', zoom=3,
                            title="Distribución Geográfica de la Necesidad de Asistencia (Tamaño = Conteo)")
    
    # 🛑 Solución para el problema de acceso (127.0.0.1)
    output_html_file = "mapa_interactivo_alzheimer.html"
    fig.write_html(output_html_file, auto_open=True) 
    print(f"\nMapa interactivo guardado y abierto en '{output_html_file}' en tu navegador.")
    
    return fig

def save_to_pdf(fig, filename="reporte_datos_alzheimer.pdf", title="Reporte de Análisis de Datos"):
    """Guarda una figura de Matplotlib en un archivo PDF."""
    if fig is None:
        print("No hay figura para exportar a PDF.")
        return

    animate_dots("Preparando el pdf", cycles=2, max_dots=3, delay=1.0)

    tm.sleep(1)  # Pausa para mejorar la experiencia del usuario
    buf = BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    image = ImageReader(buf)

    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, height - 72, title)

    # Lógica para centrar la imagen
    img_aspect = fig.get_figwidth() / fig.get_figheight()
    max_width, max_height = width - 144, height - 150

    img_width = min(500, max_width)
    img_height = img_width / img_aspect

    if img_height > max_height:
        img_height = max_height
        img_width = img_height * img_aspect

    x = (width - img_width) / 2
    y = (height - img_height) / 2 - 50

    c.drawImage(image, x, y, width=img_width, height=img_height)

    animate_dots("Exportando el pdf", cycles=2, max_dots=3, delay=1.0)

    tm.sleep(1)  # Pausa para mejorar la experiencia del usuario

    c.save()
    abs_path = os.path.abspath(filename)
    print(f"Pdf listo, lo puede encontrar en {abs_path}")
    plt.close(fig) # Cierra la figura de Matplotlib

def main_menu(df):
    """Muestra el menú interactivo para el usuario."""
    while True:
        print("\n" + "="*50)
        print("         MENÚ DE VISUALIZACIÓN EXTENDIDO")
        print("="*50)
        print("1. Distribución por Género y Edad (Gráfico Circular)")
        print("2. Distribución por Etnia (Gráfico de Barras)")
        print("3. Distribución por Ubicación/Estado (Gráfico de Barras)")
        print("4. Distribución Geográfica (Mapa Interactivo - Plotly)")
        print("5. Tendencia Histórica por Año (Gráfico de Línea)")
        print("6. Salir")
        print("-" * 50)

        choice = input("Ingrese el número de su elección: ")
        fig_to_export = None

        if choice == '1':
            fig_to_export = visualize_age_gender_pie(df)
            plt.show()
            report_title = "Distribución de Datos por Género y Edad"
            file_name = "reporte_genero_edad.pdf"

        elif choice == '2':
            fig_to_export = visualize_ethnicity_bar(df)
            plt.show()
            report_title = "Distribución de Datos por Etnia"
            file_name = "reporte_etnia.pdf"

        elif choice == '3':
            fig_to_export = visualize_location_bar(df)
            plt.show()
            report_title = "Distribución de Datos por Ubicación"
            file_name = "reporte_ubicacion.pdf"

        elif choice == '4':
            # Opción 4 (Plotly) se maneja aparte y salta la lógica de exportación a PDF
            visualize_geography_map(df)
            continue

        elif choice == '5':
            fig_to_export = visualize_timeline(df)
            plt.show()
            report_title = "Tendencia Histórica por Año"
            file_name = "reporte_linea_tiempo.pdf"

        elif choice == '6':
            print("Saliendo del menú. ¡Hasta luego! 👋")
            break

        else:
            print("Opción no válida. Por favor, ingrese un número del 1 al 6.")
            continue

        # Lógica de Exportación (solo se ejecuta para las opciones 1, 2, 3, 5)
        if fig_to_export:
            export = input("¿Desea exportar este gráfico a PDF? (s/n): ").lower()
            if export == 's':
                save_to_pdf(fig_to_export, filename=file_name, title=report_title)
            else:
                plt.close(fig_to_export) # Asegura que la figura se cierre

if __name__ == "__main__":
    # Esta sección se ejecuta al correr el script directamente en VS Code
    print("\nIniciando análisis de datos...")
    main_menu(df_renamed)
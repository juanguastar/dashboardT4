# Análisis Global de Centrales Eléctricas (Global Power Plant Database)

Dashboard interactivo desarrollado en Python y Streamlit para explorar la distribución tecnológica, capacidad instalada (MW), generación estimada (GWh) y evolución histórica de 28,661 centrales eléctricas alrededor del mundo.

## Enlace a la aplicación publicada
* **Dashboard en vivo (Streamlit Community Cloud):** [https://centrales-electricas-juan.streamlit.app/]

## Hallazgos principales
* **Tener muchas plantas no equivale a mayor potencia:** Aunque las instalaciones solares son muy numerosas en años recientes, tienen una escala individual pequeña (10.63 MW en promedio), mientras que tecnologías tradicionales como la nuclear (2,053 MW), el carbón (856 MW) y las grandes hidroeléctricas (148.69 MW) concentran la mayor parte de la potencia global.
* **Diferencia estadísticamente comprobada:** La prueba t-Student entre centrales hidroeléctricas y parques solares ($t = 20.67$, $p = 2.89 \times 10^{-92}$) confirma que la brecha de capacidad responde a diferencias estructurales de escala y no al azar.
* **Relación directa entre potencia y generación:** Existe una correlación positiva clara entre la capacidad instalada de cada central y su generación anual estimada.

## Vista previa del dashboard
![Vista previa del dashboard](Dashboard.png)

## Cómo ejecutar la aplicación localmente (Windows)
1. Descarga o clona este repositorio y abre la carpeta del proyecto (por ejemplo, `Tarea4_GlobalPowerPlant`), verificando que contenga los archivos `app.py`, `global_power_plant_database.csv` y `requirements.txt`.
2. Abre una terminal (`cmd`) dentro de esa carpeta (haciendo clic en la barra de dirección del Explorador de archivos, escribiendo `cmd` y presionando **Enter**).
3. Instala las librerías necesarias ejecutando:
   ```cmd
   python -m pip install -r requirements.txt
4. Ejecuta el dashboard con el siguiente comando:
   ```cmd
   python -m streamlit run app.py


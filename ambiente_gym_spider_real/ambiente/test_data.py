import requests
import time


SERVER_URL = 'http://172.16.127.110:5000/sensor_data'


sensor_data = {}


def get_data_from_spider(IP,PORT):
    SERVER_URL='http://'+str(IP)+':'+str(PORT)+'/sensor_data'
    try:
        response = requests.get(SERVER_URL)  # Ahora usamos GET para recibir datos
        if response.status_code == 200:
            sensor_data = response.json()  # Guardamos los datos en la variable
            #print('Datos actuales:', sensor_data)  # Imprimimos los datos reales
    except requests.exceptions.RequestException as e:
        print(f'Error al realizar la solicitud: {e}')
    return sensor_data


'Definir la IP y el Puerto de el ambiente antes de inicializar'

sensor_data=get_data_from_spider("172.16.127.110",PORT="5000")
print(sensor_data)
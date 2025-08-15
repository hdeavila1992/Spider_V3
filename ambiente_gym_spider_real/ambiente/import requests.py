import requests
import time

SERVER_URL = 'http://172.16.127.128:5000/sensor_data'

while True:
    try:
        response = requests.get(SERVER_URL) 
        
        if response.status_code == 200:
            sensor_data = response.json()  
            
           
            aceleraciones = sensor_data.get('aceleracion', [])
            dt = 1  # Intervalo de tiempo en segundos (ajústalo según corresponda)
            
            if len(aceleraciones) >= 3:
                # Tomar los últimos 3 valores
                ultimas_aceleraciones = aceleraciones[-3:]
                
                # Integración numérica (Regla de Euler)
                velocidad = 0  # Suponiendo velocidad inicial cero
                for a in ultimas_aceleraciones:
                    velocidad += a * dt  # v = v0 + a * t
                
                print(f'Datos actuales: {sensor_data}')
                print(f'Velocidad calculada de los últimos 3 valores: {velocidad:.2f} m/s')
            else:
                print(f'Datos insuficientes para calcular velocidad. Aceleraciones recibidas: {aceleraciones}')
        
        else:
            print(f'Error al acceder a los datos. Código de estado: {response.status_code}')
    
    except requests.exceptions.RequestException as e:
        print(f'Error al realizar la solicitud: {e}')
    
    time.sleep(1)  # Esperar 1 segundo antes de la siguiente solicitud

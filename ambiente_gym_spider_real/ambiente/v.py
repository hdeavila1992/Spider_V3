import requests
import time

SERVER_URL = 'http://172.16.121.104:5000/sensor_data'

# Historial de aceleraciones en cada eje
historial_ax = []
historial_ay = []
historial_az = []

dt = 1  
g = 9.8 
umbral_ruido = 0.02  

# Inicializar velocidades
vx, vy, vz = 0, 0, 0  

while True:
    try:
        response = requests.get(SERVER_URL)  # Obtener datos del servidor
        
        if response.status_code == 200:
            sensor_data = response.json()  # Guardar los datos recibidos
            
            # Extraer valores de aceleración en cada eje
            ax = sensor_data.get('ax', 0)
            ay = sensor_data.get('ay', 0)
            az = sensor_data.get('az', 0) - g  

            # Filtrar ruido (si la aceleración es menor que el umbral, la ignoramos)
            ax = ax if abs(ax) > umbral_ruido else 0
            ay = ay if abs(ay) > umbral_ruido else 0
            az = az if abs(az) > umbral_ruido else 0

            
            historial_ax.append(ax)
            historial_ay.append(ay)
            historial_az.append(az)

            
            if len(historial_ax) > 3:
                historial_ax.pop(0)
                historial_ay.pop(0)
                historial_az.pop(0)

            if len(historial_ax) == 3:
                
                ax_f = sum(historial_ax) / 3
                ay_f = sum(historial_ay) / 3
                az_f = sum(historial_az) / 3

                
                vx += ax_f * dt
                vy += ay_f * dt
                vz += az_f * dt

                
                if abs(ax_f) < umbral_ruido and abs(ay_f) < umbral_ruido and abs(az_f) < umbral_ruido:
                    vx, vy, vz = 0, 0, 0

                print(f'Datos actuales: {sensor_data}')
                print(f'Velocidades calculadas:')
                print(f'  - vx: {vx:.2f} m/s')
                print(f'  - vy: {vy:.2f} m/s')
                print(f'  - vz: {vz:.2f} m/s')

            else:
                print(f'Datos insuficientes para calcular velocidad. Aceleraciones almacenadas: {len(historial_ax)}')
        
        else:
            print(f'Error al acceder a los datos. Código de estado: {response.status_code}')
    
    except requests.exceptions.RequestException as e:
        print(f'Error al realizar la solicitud: {e}')
    
    time.sleep(1) 

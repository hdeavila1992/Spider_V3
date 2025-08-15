import requests

# URL del servidor
url = 'http://172.16.121.104:5000/move_spider'

# Ejemplo: levantar la pata frontal izquierda
angles = [

    90, 20, 90,  # front_left - levantada
    90, 90, 90,   # resto de las patas en posición normal
    90, 90, 90,
    90, 90, 90,
    90, 90, 90,
    90, 90, 90
]

# Enviar los nuevos ángulos
response = requests.post(url, json={'angles': angles})
print(response.json())

""""""""""

angles = [
    60, 0, 180,  # front_left - levantada
    90, 90, 90,   # resto de las patas en posición normal
    130, 140, 90,
    90, 90, 90,
    90, 110, 110,
    90, 90, 90
]

# Enviar los nuevos ángulos
response = requests.post(url, json={'angles': angles})
print(response.json())
"""""""""



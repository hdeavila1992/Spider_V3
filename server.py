from flask import Flask, request, jsonify

app = Flask(__name__)

# Variables globales
sensor_data = {}
current_angles = [90] * 18  # Inicializamos con valores neutrales

@app.route('/move_spider', methods=['GET', 'POST'])
def move_spider():
    global current_angles
    
    if request.method == 'GET':
        return jsonify({
            'status': 'success',
            'angles': current_angles
        })
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            angles = data.get('angles', [])

            if len(angles) != 18:
                return jsonify({'error': 'Se requieren exactamente 18 ángulos'}), 400

            if not all(0 <= angle <= 180 for angle in angles):
                return jsonify({'error': 'Todos los ángulos deben estar entre 0 y 180 grados'}), 400

            current_angles = angles  # Guardamos los nuevos ángulos
            return jsonify({
                'status': 'success',
                'message': 'Ángulos recibidos correctamente',
                'angles': angles
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

@app.route('/sensor_data', methods=['POST', 'GET'])
def handle_sensor_data():
    global sensor_data
    try:
        if request.method == 'POST':
            # Guardamos los datos recibidos
            data = request.get_json()
            sensor_data = data
            print("Datos recibidos:", sensor_data)  # Para depuración
            return jsonify({'status': 'success', 'message': 'Datos del sensor recibidos correctamente'}), 200
        
        elif request.method == 'GET':
            # Devolver los datos almacenados
            return jsonify(sensor_data), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

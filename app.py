import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

# 1. Configuración de la Base de Datos
def get_db_connection():
    # Esto creará un archivo llamado "usuarios.db" automáticamente si no existe
    conn = sqlite3.connect('usuarios.db')
    conn.row_factory = sqlite3.Row  # Permite tratar las filas como diccionarios
    return conn

def inicializar_bd():
    conn = get_db_connection()
    # Creamos la tabla si es la primera vez que ejecutamos el servidor
    conn.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            email TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Ejecutamos la inicialización antes de arrancar
inicializar_bd()

# ---------------------------------------------------------
# RUTAS DE LA API (CRUD)
# ---------------------------------------------------------

# LEER todos los usuarios
@app.route('/usuarios', methods=['GET'])
def obtener_usuarios():
    conn = get_db_connection()
    usuarios_db = conn.execute('SELECT * FROM usuarios').fetchall()
    conn.close()
    
    # Convertimos los resultados de SQL a una lista de diccionarios JSON
    lista_usuarios = [dict(user) for user in usuarios_db]
    return jsonify(lista_usuarios), 200

# LEER un usuario por ID
@app.route('/usuarios/<id>', methods=['GET'])
def obtener_usuario(id):
    conn = get_db_connection()
    usuario = conn.execute('SELECT * FROM usuarios WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if usuario:
        return jsonify(dict(usuario)), 200
    return jsonify({"error": "Usuario no encontrado"}), 404

# CREAR un usuario
@app.route('/usuarios', methods=['POST'])
def crear_usuario():
    data = request.get_json()
    user_id = data.get('id')
    nombre = data.get('nombre')
    email = data.get('email', '')
    
    if not user_id or not nombre:
        return jsonify({"error": "El ID y el Nombre son obligatorios"}), 400
    
    try:
        conn = get_db_connection()
        conn.execute('INSERT INTO usuarios (id, nombre, email) VALUES (?, ?, ?)', 
                     (user_id, nombre, email))
        conn.commit()
        conn.close()
        return jsonify({"mensaje": "Usuario guardado en base de datos"}), 201
    except sqlite3.IntegrityError:
        # Esto salta automáticamente si intentas crear un ID que ya existe
        return jsonify({"error": "Ya existe un usuario con ese ID"}), 400

# ACTUALIZAR un usuario
@app.route('/usuarios/<id>', methods=['PUT'])
def actualizar_usuario(id):
    data = request.get_json()
    nombre = data.get('nombre')
    email = data.get('email')
    
    conn = get_db_connection()
    cursor = conn.execute('UPDATE usuarios SET nombre = ?, email = ? WHERE id = ?', 
                          (nombre, email, id))
    conn.commit()
    filas_modificadas = cursor.rowcount
    conn.close()
    
    if filas_modificadas == 0:
        return jsonify({"error": "Usuario no encontrado"}), 404
        
    return jsonify({"mensaje": "Usuario actualizado"}), 200

# BORRAR un usuario
@app.route('/usuarios/<id>', methods=['DELETE'])
def borrar_usuario(id):
    conn = get_db_connection()
    cursor = conn.execute('DELETE FROM usuarios WHERE id = ?', (id,))
    conn.commit()
    filas_borradas = cursor.rowcount
    conn.close()
    
    if filas_borradas == 0:
        return jsonify({"error": "Usuario no encontrado"}), 404
        
    return jsonify({"mensaje": "Usuario eliminado permanentemente"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)
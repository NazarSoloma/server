from flask import Flask, send_from_directory, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS

app = Flask(__name__, static_folder='.')
CORS(app)
app.config['SECRET_KEY'] = 'secret'
socketio = SocketIO(app, cors_allowed_origins="*")

players = {}

@app.route('/')
def index():
    return send_from_directory('.', 'web_client.html')


@socketio.on('connect')
def handle_connect():
    players[request.sid] = {
        'position': [0, 2, 5],
        'rotation': [0, 0, 0]
    }

    emit('current_players', players)

    emit('player_connected', {
        'id': request.sid,
        'player': players[request.sid]
    }, broadcast=True, include_self=False)

    print("Connected:", request.sid)


@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in players:
        del players[request.sid]
        emit('player_disconnected', {'id': request.sid}, broadcast=True)
        print("Disconnected:", request.sid)


@socketio.on('player_move')
def handle_player_move(data):
    if request.sid in players:
        players[request.sid]['position'] = data['position']
        players[request.sid]['rotation'] = data['rotation']

        emit('player_moved', {
            'id': request.sid,
            'position': data['position'],
            'rotation': data['rotation']
        }, broadcast=True, include_self=False)


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)

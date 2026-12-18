import os

from app import create_app, socketio, db

app = create_app()

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', '0').lower() in ('1', 'true', 'yes')
    socketio.run(app, debug=debug)

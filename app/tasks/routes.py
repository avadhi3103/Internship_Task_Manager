from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, socketio
from app.models import Task

tasks_bp = Blueprint('tasks', __name__)

VALID_PRIORITIES = {'low', 'medium', 'high'}
VALID_STATUSES = {'pending', 'in_progress', 'completed'}


def validate_choices(data):
    """Return an error message if priority/status is present but not allowed."""
    if 'priority' in data and data['priority'] not in VALID_PRIORITIES:
        return f"priority must be one of: {', '.join(sorted(VALID_PRIORITIES))}"
    if 'status' in data and data['status'] not in VALID_STATUSES:
        return f"status must be one of: {', '.join(sorted(VALID_STATUSES))}"
    return None


@tasks_bp.route('/', methods=['GET'])
@jwt_required()
def get_tasks():
    user_id = get_jwt_identity()
    tasks = Task.query.filter_by(user_id=user_id).all()
    return jsonify([t.to_dict() for t in tasks]), 200


@tasks_bp.route('/', methods=['POST'])
@jwt_required()
def add_task():
    user_id = get_jwt_identity()
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data.get('title'):
        return jsonify({'error': 'title is required'}), 400
    error = validate_choices(data)
    if error:
        return jsonify({'error': error}), 400

    task = Task(
        user_id=user_id,
        title=data['title'],
        description=data.get('description', ''),
        priority=data.get('priority', 'medium'),
        status=data.get('status', 'pending')
    )
    db.session.add(task)
    db.session.commit()

    socketio.emit('task_updated', task.to_dict(), room=f"user_{user_id}")

    return jsonify(task.to_dict()), 201


@tasks_bp.route('/<int:id>', methods=['PATCH'])
@jwt_required()
def update_task(id):
    user_id = get_jwt_identity()
    task = Task.query.filter_by(id=id, user_id=user_id).first()

    if not task:
        return jsonify({'error': 'task not found'}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'error': 'request body must be a JSON object'}), 400
    error = validate_choices(data)
    if error:
        return jsonify({'error': error}), 400

    if 'title' in data:
        if not isinstance(data['title'], str) or not data['title'].strip():
            return jsonify({'error': 'title cannot be empty'}), 400
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'priority' in data:
        task.priority = data['priority']
    if 'status' in data:
        task.status = data['status']

    db.session.commit()

    socketio.emit('task_updated', task.to_dict(), room=f"user_{user_id}")

    return jsonify(task.to_dict()), 200


@tasks_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_task(id):
    user_id = get_jwt_identity()
    task = Task.query.filter_by(id=id, user_id=user_id).first()

    if not task:
        return jsonify({'error': 'task not found'}), 404

    db.session.delete(task)
    db.session.commit()

    socketio.emit('task_deleted', {'id': id}, room=f"user_{user_id}")

    return jsonify({'message': 'task deleted'}), 200
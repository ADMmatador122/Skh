#!/usr/bin/env python3
"""
Basic Flask Server Implementation
A versatile web server that can be used for various applications
"""

from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_cors import CORS
import os
import logging
from datetime import datetime

# Initialize Flask application
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['DEBUG'] = os.environ.get('DEBUG', 'False').lower() == 'true'
app.config['HOST'] = os.environ.get('HOST', '0.0.0.0')
app.config['PORT'] = int(os.environ.get('PORT', 5000))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# In-memory storage (replace with database in production)
users = []
messages = []

@app.route('/')
def index():
    """Home page endpoint"""
    return jsonify({
        'message': 'Welcome to the Flask Server',
        'status': 'running',
        'timestamp': datetime.now().isoformat(),
        'endpoints': {
            'home': '/',
            'health': '/health',
            'api_docs': '/api/docs',
            'users': '/api/users',
            'messages': '/api/messages'
        }
    })

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/docs')
def api_docs():
    """API documentation endpoint"""
    docs = {
        'endpoints': {
            'GET /': 'Server information',
            'GET /health': 'Health check',
            'GET /api/users': 'Get all users',
            'POST /api/users': 'Create new user',
            'GET /api/users/<user_id>': 'Get user by ID',
            'GET /api/messages': 'Get all messages',
            'POST /api/messages': 'Create new message'
        }
    }
    return jsonify(docs)

# User management endpoints
@app.route('/api/users', methods=['GET'])
def get_users():
    """Get all users"""
    return jsonify({
        'users': users,
        'count': len(users)
    })

@app.route('/api/users', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data or 'email' not in data:
            return jsonify({'error': 'Name and email are required'}), 400
        
        user_id = len(users) + 1
        new_user = {
            'id': user_id,
            'name': data['name'],
            'email': data['email'],
            'created_at': datetime.now().isoformat()
        }
        
        users.append(new_user)
        logger.info(f"User created: {new_user['name']}")
        
        return jsonify(new_user), 201
        
    except Exception as e:
        logger.error(f"Error creating user: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/users/<int:user_id>')
def get_user(user_id):
    """Get user by ID"""
    user = next((u for u in users if u['id'] == user_id), None)
    
    if user:
        return jsonify(user)
    else:
        return jsonify({'error': 'User not found'}), 404

# Message management endpoints
@app.route('/api/messages', methods=['GET'])
def get_messages():
    """Get all messages"""
    return jsonify({
        'messages': messages,
        'count': len(messages)
    })

@app.route('/api/messages', methods=['POST'])
def create_message():
    """Create a new message"""
    try:
        data = request.get_json()
        
        if not data or 'content' not in data or 'user_id' not in data:
            return jsonify({'error': 'Content and user_id are required'}), 400
        
        # Check if user exists
        user = next((u for u in users if u['id'] == data['user_id']), None)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        message_id = len(messages) + 1
        new_message = {
            'id': message_id,
            'content': data['content'],
            'user_id': data['user_id'],
            'user_name': user['name'],
            'created_at': datetime.now().isoformat()
        }
        
        messages.append(new_message)
        logger.info(f"Message created by user {user['name']}")
        
        return jsonify(new_message), 201
        
    except Exception as e:
        logger.error(f"Error creating message: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'error': 'Method not allowed'}), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    logger.info(f"Starting server on {app.config['HOST']}:{app.config['PORT']}")
    
    # Development server (use production server like Gunicorn for production)
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
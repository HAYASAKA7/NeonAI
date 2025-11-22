from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import APISettings, User
from app.services.openai_service import OpenAIService
import os

bp = Blueprint('settings', __name__, url_prefix='/api/settings')

# Default user ID for non-authenticated requests
DEFAULT_USER_ID = 1

def create_voice_directories(base_path):
    """Create voice file directories under the given base path"""
    try:
        if not base_path:
            return False
        
        # Create base directory if it doesn't exist
        if not os.path.exists(base_path):
            os.makedirs(base_path, exist_ok=True)
        
        # Create two subdirectories
        response_voices_path = os.path.join(base_path, 'response_voices')
        tts_files_path = os.path.join(base_path, 'tts_generated')
        
        os.makedirs(response_voices_path, exist_ok=True)
        os.makedirs(tts_files_path, exist_ok=True)
        
        return True
    except Exception as e:
        print(f"[Settings] Error creating voice directories: {str(e)}")
        return False

@bp.route('/api-config', methods=['GET'])
@jwt_required(optional=True)
def get_api_config():
    """Get user's API configuration"""
    try:
        user_id = int(get_jwt_identity())
    except:
        user_id = DEFAULT_USER_ID
    
    settings = APISettings.query.filter_by(user_id=user_id).first()
    
    if not settings:
        # Create default settings if not exists
        settings = APISettings(user_id=user_id, use_default_api=True)
        db.session.add(settings)
        db.session.commit()
    
    return jsonify(settings.to_dict(include_key=False)), 200

@bp.route('/api-config', methods=['PUT'])
@jwt_required(optional=True)
def update_api_config():
    """Update user's API configuration"""
    try:
        user_id = int(get_jwt_identity())
    except:
        user_id = DEFAULT_USER_ID
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    settings = APISettings.query.filter_by(user_id=user_id).first()
    
    if not settings:
        settings = APISettings(user_id=user_id)
        db.session.add(settings)
    
    # Update settings
    use_default = data.get('use_default_api', True)
    settings.use_default_api = use_default
    
    if not use_default:
        api_key = data.get('api_key')
        base_url = data.get('base_url', '').strip()
        model = data.get('model', 'gpt-3.5-turbo')
        
        if not api_key:
            return jsonify({'error': 'API key is required when not using default'}), 400
        
        # Default to OpenAI official endpoint if base URL not provided
        if not base_url:
            base_url = 'https://api.openai.com/v1'
        
        # Validate API key with the provided base URL (supports transferred APIs)
        openai_service = OpenAIService()
        print(f"[Settings API] Validating API key with base URL: {base_url}")
        if not openai_service.validate_api_key(api_key, base_url):
            return jsonify({'error': 'Invalid API key or base URL. Please check your credentials and endpoint.'}), 400
        
        settings.set_api_key(api_key)
        settings.base_url = base_url
        settings.model = model
    
    # Update TTS settings (optional)
    if 'enable_tts' in data:
        settings.enable_tts = data.get('enable_tts', False)
    
    if 'tts_voice' in data:
        settings.tts_voice = data.get('tts_voice', 'alloy')
    
    # Update voice choice (user selected voice for TTS)
    if 'voice_choice' in data:
        voice_choice = data.get('voice_choice', 'alloy')
        # Validate voice choice
        valid_voices = ['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer']
        if voice_choice in valid_voices:
            settings.voice_choice = voice_choice
        else:
            return jsonify({'error': f'Invalid voice choice. Must be one of: {", ".join(valid_voices)}'}), 400
    
    # Update voice files path and create directory structure
    if 'voice_files_path' in data:
        voice_files_path = data.get('voice_files_path', '').strip()
        if voice_files_path:
            # Validate and create directories
            if create_voice_directories(voice_files_path):
                settings.voice_files_path = voice_files_path
                print(f"[Settings] Voice directories created at: {voice_files_path}")
            else:
                return jsonify({'error': f'Failed to create voice directories at path: {voice_files_path}'}), 400
        else:
            settings.voice_files_path = None
    
    db.session.commit()
    
    return jsonify({
        'message': 'API configuration updated',
        'settings': settings.to_dict(include_key=False)
    }), 200

@bp.route('/profile', methods=['GET'])
@jwt_required(optional=True)
def get_profile():
    """Get user profile"""
    try:
        user_id = int(get_jwt_identity())
    except:
        user_id = DEFAULT_USER_ID
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user.to_dict()), 200

@bp.route('/profile', methods=['PUT'])
@jwt_required(optional=True)
def update_profile():
    """Update user profile"""
    try:
        user_id = int(get_jwt_identity())
    except:
        user_id = DEFAULT_USER_ID
    data = request.get_json()
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if 'email' in data:
        new_email = data.get('email', '').strip().lower()
        if new_email != user.email:
            if User.query.filter_by(email=new_email).first():
                return jsonify({'error': 'Email already in use'}), 409
            user.email = new_email
    
    db.session.commit()
    
    return jsonify({
        'message': 'Profile updated',
        'user': user.to_dict()
    }), 200

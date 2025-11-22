from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import ChatHistory
from app.services.openai_service import OpenAIService
from app.services.test_music_agent import MusicAgent
import json
import uuid
import os

bp = Blueprint('chat', __name__, url_prefix='/api/chat')

@bp.route('/test-auth', methods=['GET', 'POST'])
@jwt_required()
def test_auth():
    """Test endpoint to verify JWT authentication works"""
    try:
        user_id = int(get_jwt_identity())
        print(f"[Auth Test] Successfully authenticated user: {user_id}")
        return jsonify({
            'status': 'ok',
            'user_id': user_id,
            'message': 'JWT authentication is working!'
        }), 200
    except Exception as e:
        print(f"[Auth Test] Failed: {str(e)}")
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 401

@bp.route('/health', methods=['GET'])
def health_check():
    """Check if OpenAI API is configured and accessible"""
    try:
        api_key = os.getenv('OPENAI_API_KEY')
        base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        
        if not api_key:
            return jsonify({
                'status': 'error',
                'message': 'OPENAI_API_KEY not configured'
            }), 400
        
        # Try to create a service to test configuration
        # Use a dummy user_id for health check
        service = OpenAIService(user_id=1)
        
        return jsonify({
            'status': 'ok',
            'api_configured': True,
            'base_url': base_url,
            'model': service.model
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@bp.route('/token-info', methods=['GET'])
@jwt_required()
def get_token_info():
    """Get token usage info for current user"""
    try:
        from app.models import TokenUsage, APISettings
        user_id = int(get_jwt_identity())
        
        # Check if user is using default API
        settings = APISettings.query.filter_by(user_id=user_id).first()
        use_default_api = settings.use_default_api if settings else True
        
        # Only return token info if using default API
        if not use_default_api:
            return jsonify({
                'use_default_api': False,
                'show_token_info': False,
                'message': 'Token tracking not applicable for custom API users'
            }), 200
        
        usage = TokenUsage.get_today_usage(user_id)
        token_data = usage.to_dict()
        token_data['use_default_api'] = True
        token_data['show_token_info'] = True
        
        return jsonify(token_data), 200
    except Exception as e:
        print(f"[Token Info Error] {str(e)}")
        return jsonify({
            'error': 'Failed to fetch token info',
            'message': str(e)
        }), 500

@bp.route('/models', methods=['GET'])
def get_available_models():
    """Get available models from OpenAI API"""
    try:
        service = OpenAIService(user_id=1)
        models = service.list_models()
        
        return jsonify({
            'models': models
        }), 200
    except Exception as e:
        print(f"[Models Endpoint Error] {str(e)}")
        # Return default models if API call fails
        return jsonify({
            'models': ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo']
        }), 200

@bp.route('/send', methods=['POST'])
@jwt_required()
def send_message():
    """Send message to OpenAI and get response"""
    try:
        user_id = int(get_jwt_identity())
        print(f"[Chat Send] User ID: {user_id}")
    except Exception as e:
        print(f"[Chat Send] Failed to get JWT identity: {str(e)}")
        return jsonify({'error': 'Authentication failed', 'message': str(e)}), 401
    
    data = request.get_json()
    
    if not data or not data.get('message'):
        return jsonify({'error': 'Message is required'}), 400
    
    message = data.get('message', '').strip()
    session_id = data.get('session_id') or str(uuid.uuid4())
    stream = data.get('stream', False)
    model = data.get('model', 'gpt-3.5-turbo')  # Get model from request
    
    if not message:
        return jsonify({'error': 'Message cannot be empty'}), 400
    
    # Get OpenAI service to check token limits early
    openai_service = OpenAIService(user_id=user_id)
    
    # Check token limits for default API users only
    has_tokens, remaining = openai_service.check_token_limit()
    if not has_tokens:
        # Get the user's token limit from TokenUsage
        from app.models import TokenUsage
        today_usage = TokenUsage.get_today_usage(user_id)
        token_limit = today_usage.token_limit
        
        return jsonify({
            'error': 'Daily token limit reached',
            'message': f'You have reached your daily token limit of {token_limit} tokens. Please try again tomorrow.',
            'remaining_tokens': 0
        }), 429  # 429 Too Many Requests
    
    # Estimate tokens needed for this message (only check if using default API)
    if remaining is not None:  # Only check for default API users
        estimated_input_tokens = openai_service.estimate_tokens(message)
        if estimated_input_tokens > remaining:
            return jsonify({
                'error': 'Insufficient tokens',
                'message': f'This message requires approximately {estimated_input_tokens} tokens, but you only have {remaining} tokens remaining today.',
                'remaining_tokens': remaining
            }), 429
    
    # Save user message to history
    user_msg = ChatHistory(
        user_id=user_id,
        session_id=session_id,
        role='user',
        content=message
    )
    db.session.add(user_msg)
    db.session.commit()
    
    try:
        # Override model if specified
        if model:
            openai_service.model = model
        
        # Get conversation history
        history = ChatHistory.query.filter_by(
            user_id=user_id,
            session_id=session_id
        ).order_by(ChatHistory.created_at).all()
        
        # Prepare messages for API
        messages = [{'role': msg.role, 'content': msg.content} for msg in history]
        
        # Get response from OpenAI
        response = openai_service.chat_completion(
            messages=messages,
            stream=stream
        )
        
        if stream:
            # Stream response
            def generate():
                full_response = ""
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        full_response += content
                        yield f"data: {json.dumps({'content': content})}\n\n"
                
                # Save assistant message after streaming completes
                assistant_msg = ChatHistory(
                    user_id=user_id,
                    session_id=session_id,
                    role='assistant',
                    content=full_response,
                    model=openai_service.model
                )
                db.session.add(assistant_msg)
                db.session.commit()
                
                # Record token usage
                total_tokens = openai_service.count_message_tokens(messages) + openai_service.estimate_tokens(full_response)
                openai_service.record_token_usage(total_tokens)
                
                yield f"data: {json.dumps({'done': True, 'session_id': session_id})}\n\n"
            
            return Response(generate(), mimetype='text/event-stream')
        else:
            # Regular response
            assistant_response = response.choices[0].message.content
            
            # Save assistant message
            assistant_msg = ChatHistory(
                user_id=user_id,
                session_id=session_id,
                role='assistant',
                content=assistant_response,
                model=openai_service.model
            )
            db.session.add(assistant_msg)
            db.session.commit()
            
            # Record token usage
            total_tokens = openai_service.count_message_tokens(messages) + openai_service.estimate_tokens(assistant_response)
            openai_service.record_token_usage(total_tokens)
            
            return jsonify({
                'session_id': session_id,
                'response': assistant_response,
                'model': openai_service.model
            }), 200
    
    except Exception as e:
        # Log the full error for debugging
        import traceback
        error_trace = traceback.format_exc()
        print(f"[Chat Error] {error_trace}")
        
        error_msg = str(e)
        return jsonify({'error': error_msg}), 500

@bp.route('/history/<session_id>', methods=['GET'])
@jwt_required()
def get_history(session_id):
    """Get chat history for a session"""
    user_id = int(get_jwt_identity())
    
    history = ChatHistory.query.filter_by(
        user_id=user_id,
        session_id=session_id
    ).order_by(ChatHistory.created_at).all()
    
    return jsonify([msg.to_dict() for msg in history]), 200

@bp.route('/sessions', methods=['GET'])
@jwt_required()
def get_sessions():
    """Get all chat sessions for current user"""
    user_id = int(get_jwt_identity())
    
    sessions = db.session.query(
        ChatHistory.session_id,
        ChatHistory.created_at
    ).filter_by(user_id=user_id).distinct(ChatHistory.session_id).all()
    
    return jsonify([{
        'session_id': session[0],
        'created_at': session[1].isoformat()
    } for session in sessions]), 200

@bp.route('/clear', methods=['DELETE'])
@jwt_required()
def clear_history():
    """Clear all chat history"""
    user_id = int(get_jwt_identity())
    
    ChatHistory.query.filter_by(user_id=user_id).delete()
    db.session.commit()
    
    return jsonify({'message': 'Chat history cleared'}), 200

@bp.route('/send-music', methods=['POST'])
@jwt_required()
def send_music_message():
    """Send message to Music Agent for prompt enhancement, then to OpenAI"""
    try:
        user_id = int(get_jwt_identity())
        print(f"[Music Agent] User ID: {user_id}")
    except Exception as e:
        print(f"[Music Agent] Failed to get JWT identity: {str(e)}")
        return jsonify({'error': 'Authentication failed', 'message': str(e)}), 401
    
    data = request.get_json()
    
    if not data or not data.get('message'):
        return jsonify({'error': 'Message is required'}), 400
    
    message = data.get('message', '').strip()
    session_id = data.get('session_id') or str(uuid.uuid4())
    
    if not message:
        return jsonify({'error': 'Message cannot be empty'}), 400
    
    # Initialize Music Agent for prompt enhancement
    music_agent = MusicAgent(user_id=user_id)
    
    # Save user message to history
    user_msg = ChatHistory(
        user_id=user_id,
        session_id=session_id,
        role='user',
        content=message
    )
    db.session.add(user_msg)
    db.session.commit()
    
    try:
        # Get conversation history
        history = ChatHistory.query.filter_by(
            user_id=user_id,
            session_id=session_id
        ).order_by(ChatHistory.created_at).all()
        
        # Prepare messages for music agent analysis
        messages = [{'role': msg.role, 'content': msg.content} for msg in history]
        
        # Get enhanced prompt info from music agent
        agent_analysis = music_agent.chat_completion(messages=messages)
        
        # Use the enhanced prompt with OpenAI API
        openai_service = OpenAIService(user_id=user_id)
        
        # Prepare messages with enhanced system instruction
        enhanced_messages = [
            {
                'role': 'system',
                'content': agent_analysis.get('system_instruction', 'You are a helpful music assistant.')
            }
        ]
        
        # Add conversation history but with the enhanced prompt for the last user message
        for i, msg in enumerate(messages):
            if i == len(messages) - 1 and msg['role'] == 'user':
                # Use enhanced prompt for the last user message
                enhanced_messages.append({
                    'role': 'user',
                    'content': agent_analysis.get('enhanced_prompt', msg['content'])
                })
            else:
                enhanced_messages.append(msg)
        
        # Get response from OpenAI with music context
        response = openai_service.chat_completion(
            messages=enhanced_messages,
            stream=False
        )
        
        # Extract response
        assistant_response = response.choices[0].message.content
        
        # Save assistant message
        assistant_msg = ChatHistory(
            user_id=user_id,
            session_id=session_id,
            role='assistant',
            content=assistant_response,
            model='music-agent'
        )
        db.session.add(assistant_msg)
        db.session.commit()
        
        # Record token usage
        total_tokens = openai_service.count_message_tokens(enhanced_messages) + openai_service.estimate_tokens(assistant_response)
        openai_service.record_token_usage(total_tokens)
        
        return jsonify({
            'session_id': session_id,
            'response': assistant_response,
            'model': 'music-agent',
            'category': agent_analysis.get('category', 'general')
        }), 200
    
    except Exception as e:
        # Log the full error for debugging
        import traceback
        error_trace = traceback.format_exc()
        print(f"[Music Agent Error] {error_trace}")
        
        error_msg = str(e)
        return jsonify({'error': error_msg}), 500


@bp.route('/send-agent', methods=['POST'])
@jwt_required()
def send_agent_message():
    """Send message to Test Agent for processing"""
    try:
        user_id = int(get_jwt_identity())
        print(f"[Test Agent] User ID: {user_id}")
    except Exception as e:
        print(f"[Test Agent] Failed to get JWT identity: {str(e)}")
        return jsonify({'error': 'Authentication failed', 'message': str(e)}), 401
    
    data = request.get_json()
    
    if not data or not data.get('message'):
        return jsonify({'error': 'Message is required'}), 400
    
    message = data.get('message', '').strip()
    session_id = data.get('session_id') or str(uuid.uuid4())
    
    if not message:
        return jsonify({'error': 'Message cannot be empty'}), 400
    
    # Import your new service
    from app.services.test_agent_service import TestAgent
    
    # Initialize Test Agent
    test_agent = TestAgent(user_id=user_id)
    
    # Save user message to history
    user_msg = ChatHistory(
        user_id=user_id,
        session_id=session_id,
        role='user',
        content=message
    )
    db.session.add(user_msg)
    db.session.commit()
    
    try:
        # Get conversation history
        history = ChatHistory.query.filter_by(
            user_id=user_id,
            session_id=session_id
        ).order_by(ChatHistory.created_at).all()
        
        # Prepare messages for agent
        messages = [{'role': msg.role, 'content': msg.content} for msg in history]
        
        # Execute agent
        agent_result = test_agent.run_agent(messages=messages)
        assistant_response = agent_result['response']
        
        # Save assistant message
        assistant_msg = ChatHistory(
            user_id=user_id,
            session_id=session_id,
            role='assistant',
            content=assistant_response,
            model='test-agent'
        )
        db.session.add(assistant_msg)
        db.session.commit()
        
        return jsonify({
            'session_id': session_id,
            'response': assistant_response,
            'model': 'test-agent'
        }), 200
    
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"[Test Agent Error] {error_trace}")
        
        error_msg = str(e)
        return jsonify({'error': error_msg}), 500

@bp.route('/send-tts', methods=['POST'])
@jwt_required()
def send_tts_message():
    """Send user message and generate TTS from user's own input"""
    try:
        user_id = int(get_jwt_identity())
        print(f"[TTS Input] User ID: {user_id}")
    except Exception as e:
        print(f"[TTS Input] Failed to get JWT identity: {str(e)}")
        return jsonify({'error': 'Authentication failed', 'message': str(e)}), 401
    
    data = request.get_json()
    
    if not data or not data.get('message'):
        return jsonify({'error': 'Message is required'}), 400
    
    message = data.get('message', '').strip()
    session_id = data.get('session_id') or str(uuid.uuid4())
    voice = data.get('voice', None)  # Will use user's saved choice if None
    tts_model = data.get('tts_model', 'tts-1')  # TTS model (different from chat model)
    
    if not message:
        return jsonify({'error': 'Message cannot be empty'}), 400
    
    # If voice not provided in request, get from user's settings
    if not voice:
        from app.models import APISettings
        settings = APISettings.query.filter_by(user_id=user_id).first()
        print(f"[TTS Input] Retrieved settings for user {user_id}: {settings}")
        if settings:
            print(f"[TTS Input] Settings voice_choice: {settings.voice_choice}")
        if settings and settings.voice_choice:
            voice = settings.voice_choice
            print(f"[TTS Input] Set voice from settings: {voice}")
        else:
            voice = 'alloy'  # Default fallback
            print(f"[TTS Input] Using default voice: {voice}")
    else:
        print(f"[TTS Input] Voice provided in request: {voice}")
    
    # Save user message to history
    user_msg = ChatHistory(
        user_id=user_id,
        session_id=session_id,
        role='user',
        content=message
    )
    db.session.add(user_msg)
    db.session.commit()
    
    try:
        from pathlib import Path
        import tempfile
        from app.models import APISettings
        
        openai_service = OpenAIService(user_id=user_id)
        
        # Try to get user's configured voice files path
        # Force a fresh query from database
        db.session.expunge_all()
        settings = APISettings.query.filter_by(user_id=user_id).first()
        print(f"[TTS Input] Settings voice_files_path: {settings.voice_files_path if settings else 'No settings'}")
        
        if settings and settings.voice_files_path:
            save_dir = Path(settings.voice_files_path) / 'tts_generated'
            print(f"[TTS Input] Using custom path: {save_dir}")
        else:
            # Fallback to temp directory
            save_dir = Path(tempfile.gettempdir()) / 'chat_tts'
            print(f"[TTS Input] Using default temp path: {save_dir}")
        
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename with format: generation_MMDD_HHMMSS.mp3
        from datetime import datetime
        timestamp = datetime.now().strftime('%m%d_%H%M%S')
        filename = f"generation_{timestamp}.mp3"
        speech_file_path = save_dir / filename
        
        print(f"[TTS Service - Input] Generating speech file: {speech_file_path}")
        
        # Generate speech from user's input message (mp3 format)
        print(f"[TTS Service - Input] Final voice selection: {voice}")
        response = openai_service.generate_speech(
            message, 
            voice=voice, 
            model=tts_model,
            format='mp3'  # Standard format for user input
        )
        response.stream_to_file(speech_file_path)
        
        print(f"[TTS Service - Input] Speech file saved successfully: {speech_file_path}")
        
        # Read the file and return as response
        with open(speech_file_path, 'rb') as f:
            audio_content = f.read()
        
        return Response(
            audio_content,
            mimetype='audio/mpeg',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Type': 'audio/mpeg'
            }
        ), 200
        
    except Exception as e:
        print(f"[TTS Input Error] {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Failed to generate speech', 'message': str(e)}), 500


@bp.route('/speak', methods=['POST'])
@jwt_required()
def text_to_speech():
    """Generate speech from AI responses using OpenAI TTS API - uses OPUS format"""
    try:
        user_id = int(get_jwt_identity())
        print(f"[TTS Request] User ID: {user_id}")
    except Exception as e:
        print(f"[TTS Request] Failed to get JWT identity: {str(e)}")
        return jsonify({'error': 'Authentication failed', 'message': str(e)}), 401
    
    data = request.get_json()
    
    if not data or not data.get('text'):
        return jsonify({'error': 'Text is required'}), 400
    
    text = data.get('text', '').strip()
    voice = data.get('voice', None)  # Will use user's saved choice if None
    model = data.get('model', 'tts-1')
    
    if not text:
        return jsonify({'error': 'Text cannot be empty'}), 400
    
    # If voice not provided in request, get from user's settings
    if not voice:
        from app.models import APISettings
        settings = APISettings.query.filter_by(user_id=user_id).first()
        print(f"[TTS Request] Retrieved settings for user {user_id}: {settings}")
        if settings:
            print(f"[TTS Request] Settings voice_choice: {settings.voice_choice}")
        if settings and settings.voice_choice:
            voice = settings.voice_choice
            print(f"[TTS Request] Set voice from settings: {voice}")
        else:
            voice = 'alloy'  # Default fallback
            print(f"[TTS Request] Using default voice: {voice}")
    else:
        print(f"[TTS Request] Voice provided in request: {voice}")
    
    try:
        from pathlib import Path
        import tempfile
        from app.models import APISettings
        
        openai_service = OpenAIService(user_id=user_id)
        
        # Try to get user's configured voice files path
        # Force a fresh query from database
        db.session.expunge_all()
        settings = APISettings.query.filter_by(user_id=user_id).first()
        print(f"[TTS Service] Settings voice_files_path: {settings.voice_files_path if settings else 'No settings'}")
        
        if settings and settings.voice_files_path:
            save_dir = Path(settings.voice_files_path) / 'response_voices'
            print(f"[TTS Service] Using custom path: {save_dir}")
        else:
            # Fallback to temp directory
            save_dir = Path(tempfile.gettempdir()) / 'chat_tts'
            print(f"[TTS Service] Using default temp path: {save_dir}")
        
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename with format: response_MMDD_HHMMSS.opus
        from datetime import datetime
        timestamp = datetime.now().strftime('%m%d_%H%M%S')
        filename = f"response_{timestamp}.opus"
        speech_file_path = save_dir / filename
        
        print(f"[TTS Service - AI Response] Generating speech file: {speech_file_path}")
        
        # Generate speech and save to file - OPUS format for AI responses
        print(f"[TTS Service - AI Response] Final voice selection: {voice}")
        response = openai_service.generate_speech(
            text, 
            voice=voice, 
            model=model,
            format='opus'  # Premium format for AI responses
        )
        response.stream_to_file(speech_file_path)
        
        print(f"[TTS Service - AI Response] Speech file saved successfully: {speech_file_path}")
        
        # Read the file and return as response
        with open(speech_file_path, 'rb') as f:
            audio_content = f.read()
        
        return Response(
            audio_content,
            mimetype='audio/ogg',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Type': 'audio/ogg'
            }
        ), 200
        
    except Exception as e:
        print(f"[TTS Error] {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Failed to generate speech', 'message': str(e)}), 500


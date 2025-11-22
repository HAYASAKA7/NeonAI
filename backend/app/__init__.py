from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
import os
from dotenv import load_dotenv

load_dotenv()

# Clear proxy environment variables to avoid httpx conflicts
# These can interfere with the OpenAI client initialization
for proxy_var in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']:
    if proxy_var in os.environ:
        print(f"[App Init] Clearing {proxy_var} environment variable to avoid httpx conflicts")
        del os.environ[proxy_var]

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///chatbot.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    app.config['JWT_ALGORITHM'] = os.getenv('JWT_ALGORITHM', 'HS256')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 7 * 24 * 60 * 60))
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    
    # CORS Configuration - Allow network access
    # Default: allow all origins in development (can be restricted via CORS_ORIGINS env var)
    cors_config = os.getenv('CORS_ORIGINS', '*')
    
    if cors_config == '*':
        # Allow all origins (development mode)
        CORS(app, 
             resources={r"/api/*": {
                "origins": "*",
                "allow_headers": ["Content-Type", "Authorization"],
                "expose_headers": ["Content-Type"],
                "supports_credentials": False,
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
            }},
            send_wildcard=True,
            vary_header=True)
    else:
        # Restrict to specific origins
        cors_origins = cors_config.split(',')
        CORS(app,
             resources={r"/api/*": {
                "origins": cors_origins,
                "allow_headers": ["Content-Type", "Authorization"],
                "expose_headers": ["Content-Type"],
                "supports_credentials": True,
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
            }},
            vary_header=True)
    
    # JWT Error Handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        print(f"[JWT] Token expired")
        return jsonify({'error': 'Token has expired', 'message': 'Your session has expired. Please login again.'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        print(f"[JWT] Invalid token: {error}")
        return jsonify({'error': 'Invalid token', 'message': 'Invalid or malformed token. Please login again.'}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        print(f"[JWT] Missing token: {error}")
        return jsonify({'error': 'Authorization required', 'message': 'Please provide a valid token.'}), 401
    
    # Register blueprints
    from app.routes import auth_bp, chat_bp, settings_bp
    app.register_blueprint(auth_bp.bp)
    app.register_blueprint(chat_bp.bp)
    app.register_blueprint(settings_bp.bp)
    
    # Create tables
    with app.app_context():
        db.create_all()
        
        # Create default user for non-authenticated requests
        from app.models import User
        default_user = User.query.filter_by(id=1).first()
        if not default_user:
            default_user = User(
                id=1,
                username='default_user',
                email='default@chatbot.local'
            )
            default_user.set_password('default_password_change_me')
            db.session.add(default_user)
            db.session.commit()
    
    return app

from app import db
from datetime import datetime
from app.utils.encryption import encrypt_data, decrypt_data

class APISettings(db.Model):
    __tablename__ = 'api_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True, index=True)
    use_default_api = db.Column(db.Boolean, default=True)
    api_key = db.Column(db.String(500), nullable=True)  # Encrypted
    base_url = db.Column(db.String(500), nullable=True)
    model = db.Column(db.String(100), default='gpt-3.5-turbo')
    enable_tts = db.Column(db.Boolean, default=False)
    tts_voice = db.Column(db.String(50), default='alloy')  # alloy, echo, fable, onyx, nova, shimmer
    voice_choice = db.Column(db.String(50), default='alloy')  # User selected voice for TTS
    voice_files_path = db.Column(db.String(500), nullable=True)  # Path to save voice files
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_api_key(self, api_key):
        """Encrypt and store API key"""
        if api_key:
            self.api_key = encrypt_data(api_key)
        else:
            self.api_key = None
    
    def get_api_key(self):
        """Decrypt and retrieve API key"""
        if self.api_key:
            return decrypt_data(self.api_key)
        return None
    
    def to_dict(self, include_key=False):
        data = {
            'id': self.id,
            'use_default_api': self.use_default_api,
            'base_url': self.base_url,
            'model': self.model,
            'enable_tts': self.enable_tts,
            'tts_voice': self.tts_voice,
            'voice_choice': self.voice_choice,
            'voice_files_path': self.voice_files_path,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        if include_key and self.api_key:
            data['api_key'] = self.get_api_key()
        return data

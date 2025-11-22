from app import db
from datetime import datetime, timedelta

class TokenUsage(db.Model):
    __tablename__ = 'token_usage'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True, default=datetime.utcnow().date)
    tokens_used = db.Column(db.Integer, default=0)
    token_limit = db.Column(db.Integer, default=50000)  # 50,000 tokens per day
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('token_usage', cascade='all, delete-orphan'))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'date': self.date.isoformat(),
            'tokens_used': self.tokens_used,
            'token_limit': self.token_limit,
            'tokens_remaining': self.token_limit - self.tokens_used,
            'usage_percentage': round((self.tokens_used / self.token_limit * 100) if self.token_limit > 0 else 0, 2),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @classmethod
    def get_today_usage(cls, user_id):
        """Get today's token usage for a user"""
        today = datetime.utcnow().date()
        usage = cls.query.filter_by(
            user_id=user_id,
            date=today
        ).first()
        
        if not usage:
            usage = cls(user_id=user_id, date=today)
            db.session.add(usage)
            db.session.commit()
        
        return usage
    
    @classmethod
    def add_tokens(cls, user_id, tokens):
        """Add tokens to today's usage"""
        usage = cls.get_today_usage(user_id)
        usage.tokens_used += tokens
        db.session.commit()
        return usage
    
    @classmethod
    def has_token_available(cls, user_id, required_tokens=100):
        """Check if user has enough tokens remaining"""
        usage = cls.get_today_usage(user_id)
        return (usage.tokens_used + required_tokens) <= usage.token_limit
    
    @classmethod
    def get_remaining_tokens(cls, user_id):
        """Get remaining tokens for today"""
        usage = cls.get_today_usage(user_id)
        return max(0, usage.token_limit - usage.tokens_used)

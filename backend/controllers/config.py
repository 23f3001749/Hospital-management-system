class Config:
    SECRET_KEY = 'super-secret'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///medico.db'
    SECURITY_PASSWORD_SALT = 'my_precious'
    SECURITY_TOKEN_AUTHENTICATION_HEADER = 'Authentication-token'
    # Use token auth only - no session-based auth to avoid conflicts
    SECURITY_TOKEN_ONLY_AUTH = True
    broker_url = "redis://localhost:6379/1"
    result_backend = "redis://localhost:6379/2"
    timezone = 'Asia/Kolkata'
    enable_utc = False
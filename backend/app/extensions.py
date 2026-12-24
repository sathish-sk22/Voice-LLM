from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Extension instances are created here without an app,
# then attached inside create_app() using .init_app(app).
cors = CORS()
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per minute"],
)

# In-memory blocklist for revoked JWTs (used on logout)
revoked_tokens: set[str] = set()

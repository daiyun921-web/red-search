# Import all the models, so that Base has them before being
# imported by Alembic
from app.db.database import Base  # noqa
from app.models.blogger import Blogger  # noqa
from app.models.brief import Brief  # noqa
from app.models.recommendation import Recommendation  # noqa
from app.models.user import User  # noqa
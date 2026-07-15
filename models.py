from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
now = datetime.now()
class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int]
    note: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now("%d.%m.%Y"))
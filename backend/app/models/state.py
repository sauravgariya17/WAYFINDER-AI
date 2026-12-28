from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class State(Base):
    __tablename__ = "states"
    __table_args__ = (
        UniqueConstraint("country_id", "name", name="uq_state_country_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    code: Mapped[str | None] = mapped_column(String(10), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False, index=True)

    country = relationship("Country", back_populates="states")
    cities = relationship(
        "City",
        back_populates="state",
        cascade="all, delete-orphan",
    )

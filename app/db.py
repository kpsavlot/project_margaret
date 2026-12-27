from sqlalchemy import create_engine, JSON, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

engine = create_engine("sqlite:///margaret.db", connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(engine)

class Base(DeclarativeBase):
    pass

class Chat(Base):
    __tablename__="chats"
    id: Mapped[int] = mapped_column(primary_key=True)
    status: Mapped[str] = mapped_column(default="active") # active, stopped, ended
    trust: Mapped[int] = mapped_column(default=3)
    agitation: Mapped[int] = mapped_column(default=3)
    facts: Mapped[list] = mapped_column(JSON, default=list)

class Turn(Base):
    __tablename__="turns"
    id: Mapped[int] = mapped_column(primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id"))
    speaker: Mapped[str] # student or margaret
    text: Mapped[str]
    analysis: Mapped[dict | None] = mapped_column(JSON, default=None)


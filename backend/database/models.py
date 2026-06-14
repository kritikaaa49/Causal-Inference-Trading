from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, JSON
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# Database configuration (using SQLite for local dev, will be swapped to PostgreSQL for AWS deployment)
SQLALCHEMY_DATABASE_URL = "sqlite:///./causal_trading.db"
# For PostgreSQL: "postgresql://user:password@postgresserver/db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    xp = Column(Integer, default=0)
    badges = Column(JSON, default=list)

class CausalModel(Base):
    __tablename__ = "causal_models"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_profiles.id"))
    name = Column(String, index=True)
    dag_structure = Column(JSON)
    target_variable = Column(String)
    treatment_variable = Column(String)

class Strategy(Base):
    __tablename__ = "strategies"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("causal_models.id"))
    name = Column(String)
    sharpe_ratio = Column(Float, default=0.0)
    performance_metrics = Column(JSON)

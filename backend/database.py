import os
from sqlalchemy import create_engine, Column, String, Integer, JSON, TIMESTAMP, BOOLEAN, ForeignKey, text
from sqlalchemy.orm import sessionmaker, relationship, declarative_base

# --- Database Configuration ---

# Get the absolute path to the project's root directory (which is one level up from this file's directory)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Construct the absolute path to the database file
DATABASE_URL = f"sqlite:///{os.path.join(PROJECT_ROOT, 'data', 'database.db')}"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# --- SQLAlchemy Table Models ---

class Entity(Base):
    __tablename__ = "entities"
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    created_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))
    updated_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'), onupdate=text('CURRENT_TIMESTAMP'))
    characteristics = Column(JSON)

    # This creates the .features attribute to easily access all related EntityFeature objects
    features = relationship("EntityFeature", back_populates="entity")



class Feature(Base):
    __tablename__ = "features"
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, index=True)
    option_a = Column(String, nullable=False)
    option_b = Column(String, nullable=False)
    description = Column(String)
    active = Column(BOOLEAN, default=True)

class EntityFeature(Base):
    __tablename__ = "entity_features"
    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_id = Column(String, ForeignKey("entities.id"), index=True)
    feature_id = Column(String, ForeignKey("features.id"), index=True)
    selected_option = Column(String, nullable=False)
    position = Column(Integer, nullable=False)
    answered_at = Column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))

    # These create the .entity and .feature attributes for back-reference
    entity = relationship("Entity", back_populates="features")
    feature = relationship("Feature")

class CharacteristicsConfig(Base):
    __tablename__ = "characteristics_config"
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    possible_values = Column(JSON) # e.g., ["value1", "value2"]
    description = Column(String)
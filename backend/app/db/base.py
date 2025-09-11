# backend/app/db/base.py
from sqlalchemy.orm import declarative_base

Base = declarative_base()

# DO NOT import models here - this causes circular imports
# Models will import Base and register themselves with Base.metadata

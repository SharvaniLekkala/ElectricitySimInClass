from sqlalchemy import Column, Integer, String, ForeignKey, Time, UniqueConstraint
from sqlalchemy.orm import relationship
from .db import Base


class ClassModel(Base):
	__tablename__ = "classes"

	id = Column(Integer, primary_key=True, index=True)
	name = Column(String(255), unique=True, nullable=False, index=True)
	description = Column(String(1024), nullable=True)

	schedules = relationship("ScheduleModel", back_populates="class_ref", cascade="all, delete-orphan")


class ScheduleModel(Base):
	__tablename__ = "schedules"

	id = Column(Integer, primary_key=True, index=True)
	class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False, index=True)
	day_of_week = Column(Integer, nullable=False)  # 0=Mon ... 6=Sun
	start_time = Column(Time, nullable=False)
	end_time = Column(Time, nullable=False)

	class_ref = relationship("ClassModel", back_populates="schedules")

	__table_args__ = (
		UniqueConstraint("class_id", "day_of_week", "start_time", "end_time", name="uq_schedule_span"),
	)

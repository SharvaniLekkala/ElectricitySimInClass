from datetime import time, datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional


class ScheduleBase(BaseModel):
	day_of_week: int = Field(ge=0, le=6)
	start_time: time
	end_time: time


class ScheduleCreate(ScheduleBase):
	pass


class ScheduleUpdate(BaseModel):
	day_of_week: Optional[int] = Field(default=None, ge=0, le=6)
	start_time: Optional[time] = None
	end_time: Optional[time] = None


class Schedule(ScheduleBase):
	id: int

	model_config = ConfigDict(from_attributes=True)


class ClassBase(BaseModel):
	name: str
	description: Optional[str] = None


class ClassCreate(ClassBase):
	schedules: Optional[List[ScheduleCreate]] = None


class ClassUpdate(BaseModel):
	name: Optional[str] = None
	description: Optional[str] = None
	schedules: Optional[List[ScheduleCreate]] = None  # replaces if provided


class Class(ClassBase):
	id: int
	schedules: List[Schedule] = []

	model_config = ConfigDict(from_attributes=True)


class PowerStateResponse(BaseModel):
	class_id: int
	timestamp: datetime
	is_power_on: bool

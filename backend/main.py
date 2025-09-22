from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

from . import models, schemas
from .db import Base, engine, get_db

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Electricity App API")

# CORS for local dev
app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=False,
	allow_methods=["*"],
	allow_headers=["*"],
)

from sqlalchemy import select
from datetime import time as dt_time, timezone


def ensure_class(db: Session, class_id: int) -> models.ClassModel:
	obj = db.get(models.ClassModel, class_id)
	if not obj:
		raise HTTPException(status_code=404, detail="Class not found")
	return obj


# Classes CRUD
@app.post("/classes", response_model=schemas.Class)
def create_class(payload: schemas.ClassCreate, db: Session = Depends(get_db)):
	if db.execute(select(models.ClassModel).where(models.ClassModel.name == payload.name)).scalar_one_or_none():
		raise HTTPException(status_code=400, detail="Class with this name already exists")
	cls = models.ClassModel(name=payload.name, description=payload.description)
	if payload.schedules:
		for sch in payload.schedules:
			if sch.end_time <= sch.start_time:
				raise HTTPException(status_code=400, detail="end_time must be after start_time")
			cls.schedules.append(models.ScheduleModel(day_of_week=sch.day_of_week, start_time=sch.start_time, end_time=sch.end_time))
	db.add(cls)
	db.commit()
	db.refresh(cls)
	return cls


@app.get("/classes", response_model=List[schemas.Class])
def list_classes(db: Session = Depends(get_db)):
	rows = db.execute(select(models.ClassModel)).scalars().all()
	return rows


@app.get("/classes/{class_id}", response_model=schemas.Class)
def get_class(class_id: int, db: Session = Depends(get_db)):
	return ensure_class(db, class_id)


@app.put("/classes/{class_id}", response_model=schemas.Class)
def update_class(class_id: int, payload: schemas.ClassUpdate, db: Session = Depends(get_db)):
	cls = ensure_class(db, class_id)
	if payload.name is not None:
		existing = db.execute(select(models.ClassModel).where(models.ClassModel.name == payload.name, models.ClassModel.id != class_id)).scalar_one_or_none()
		if existing:
			raise HTTPException(status_code=400, detail="Class with this name already exists")
		cls.name = payload.name
	if payload.description is not None:
		cls.description = payload.description
	if payload.schedules is not None:
		cls.schedules.clear()
		for sch in payload.schedules:
			if sch.end_time <= sch.start_time:
				raise HTTPException(status_code=400, detail="end_time must be after start_time")
			cls.schedules.append(models.ScheduleModel(day_of_week=sch.day_of_week, start_time=sch.start_time, end_time=sch.end_time))
	db.add(cls)
	db.commit()
	db.refresh(cls)
	return cls


@app.delete("/classes/{class_id}", status_code=204)
def delete_class(class_id: int, db: Session = Depends(get_db)):
	cls = ensure_class(db, class_id)
	db.delete(cls)
	db.commit()
	return None


# Schedules CRUD
@app.post("/classes/{class_id}/schedules", response_model=schemas.Schedule)
def create_schedule(class_id: int, payload: schemas.ScheduleCreate, db: Session = Depends(get_db)):
	ensure_class(db, class_id)
	if payload.end_time <= payload.start_time:
		raise HTTPException(status_code=400, detail="end_time must be after start_time")
	obj = models.ScheduleModel(class_id=class_id, day_of_week=payload.day_of_week, start_time=payload.start_time, end_time=payload.end_time)
	db.add(obj)
	db.commit()
	db.refresh(obj)
	return obj


@app.put("/schedules/{schedule_id}", response_model=schemas.Schedule)
def update_schedule(schedule_id: int, payload: schemas.ScheduleUpdate, db: Session = Depends(get_db)):
	obj = db.get(models.ScheduleModel, schedule_id)
	if not obj:
		raise HTTPException(status_code=404, detail="Schedule not found")
	if payload.day_of_week is not None:
		obj.day_of_week = payload.day_of_week
	if payload.start_time is not None:
		obj.start_time = payload.start_time
	if payload.end_time is not None:
		obj.end_time = payload.end_time
	if obj.end_time <= obj.start_time:
		raise HTTPException(status_code=400, detail="end_time must be after start_time")
	db.add(obj)
	db.commit()
	db.refresh(obj)
	return obj


@app.delete("/schedules/{schedule_id}", status_code=204)
def delete_schedule(schedule_id: int, db: Session = Depends(get_db)):
	obj = db.get(models.ScheduleModel, schedule_id)
	if not obj:
		raise HTTPException(status_code=404, detail="Schedule not found")
	db.delete(obj)
	db.commit()
	return None


# Power state over class schedules
@app.get("/power_state", response_model=schemas.PowerStateResponse)
def power_state(class_id: int = Query(...), timestamp: Optional[datetime] = Query(None), db: Session = Depends(get_db)):
	cls = ensure_class(db, class_id)
	# Normalize timestamp to server local time to align with stored local schedule times
	ts = timestamp or datetime.now()
	if ts.tzinfo is not None:
		local_tz = datetime.now().astimezone().tzinfo
		ts = ts.astimezone(local_tz)
	weekday = ts.weekday()
	t: dt_time = ts.time()
	match = db.execute(
		select(models.ScheduleModel)
			.where(models.ScheduleModel.class_id == cls.id)
			.where(models.ScheduleModel.day_of_week == weekday)
			.where(models.ScheduleModel.start_time <= t)
			.where(models.ScheduleModel.end_time > t)
	).scalar_one_or_none()
	return schemas.PowerStateResponse(class_id=cls.id, timestamp=ts, is_power_on=match is not None)


@app.get("/health")
def health():
	return {"status": "ok"}

import os
import logging
import shutil
import uuid
from datetime import datetime, timedelta, date
from contextlib import asynccontextmanager
from typing import Union, Any, Optional, List, Annotated, Dict
from passlib.context import CryptContext
from jose import jwt, JWTError
from sqlalchemy import extract, create_engine, Column, Integer, String, Boolean, Float, DateTime, Date, text, or_, and_, desc, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker, aliased
from pydantic import BaseModel
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi import Depends, FastAPI, HTTPException, status, APIRouter, UploadFile, File, Query
from datetime import datetime, timedelta, timezone, date
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from enum import Enum
from models import *
from pathlib import Path
from io import BytesIO
from PIL import Image
from fastapi.responses import FileResponse
from services.device_service import create_device_record
from zoneinfo import ZoneInfo

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM')
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES'))
ORGIN = os.getenv('ORGIN')
USERNAME = os.getenv('DEFAULT_USERNAME')
PASSWORD = os.getenv('DEFAULT_PASSWORD')


# ///////////////////////////////REMOVE///////////////////////////////////////

# DEVICE FILE STORAGE CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIRECTORY = Path(
    os.getenv(
        "DEVICE_UPLOAD_DIRECTORY",
        "uploads/devices"
    )
)

if not UPLOAD_DIRECTORY.is_absolute():
    UPLOAD_DIRECTORY = BASE_DIR / UPLOAD_DIRECTORY

UPLOAD_DIRECTORY = UPLOAD_DIRECTORY.resolve()

UPLOAD_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True
)

MAX_DEVICE_FILES = 3

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_FILE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf"
}

# ///////////////////////////////REMOVE///////////////////////////////////////

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

# This function creates a defualt user in database
def defualt_user():

    db:Session = SessionLocal()
    bcrypt_context = CryptContext(schemes=['bcrypt'])

    try:

        defualt_user = db.query(Users).filter(Users.email == USERNAME).first()

        if not defualt_user:
            logging.info("Creating defualt user ...")

            user = Users(
                firstname = "ICT",
                lastname = "DEV",
                email = USERNAME,
                password = bcrypt_context.hash(PASSWORD),
                role_id = 1,
                active = True,
                date_created = date.today(),
                last_updated = None,
            )

            db.add(user)
            db.commit()
            db.refresh(user)

            logging.info("Ddefualt user added.")
        else:
            logging.info("Defualt user already exists.")

    except Exception as e:
        logging.error(f"Error in creating defualt user: {str(e)}")
    finally:
        db.close()

# This function creates defualt roles in database
def default_roles():

    db:Session = SessionLocal()

    try:

        default_roles = db.query(Roles).first()

        if not default_roles:
            logging.info("Creating default roles ...")

            role_1 = Roles(
                role_id = 1,
                role_name = "Administrator",
            )
            db.add(role_1)

            role_2 = Roles(
                role_id = 2,
                role_name = "Supervisor",
            )
            db.add(role_2)

            role_3 = Roles(
                role_id = 3,
                role_name = "Technician",
            )
            db.add(role_3)

            role_4 = Roles(
                role_id = 4,
                role_name = "View Only",
            )
            db.add(role_4)


            db.commit()

            logging.info("Default Roles added.")
        else:
            logging.info("Roles already exists.")

    except Exception as e:
        logging.error(f"Error in creating default roles: {str(e)}")
        db.rollback()
    finally:
        db.close()

# This function creates defualt statuses in database
def default_statuses():

    db:Session = SessionLocal()

    try:

        default_statuses = db.query(SystemStatus).first()

        if not default_statuses:
            logging.info("Creating default statuses ...")

            status_1 = SystemStatus(
                status_id = 1,
                status_description = "Malfunction/Being repaired",
            )
            db.add(status_1)

            status_2 = SystemStatus(
                status_id = 2,
                status_description = "Being Upgraded",
            )
            db.add(status_2)

            status_3 = SystemStatus(
                status_id = 3,
                status_description = "Unassigned",
            )
            db.add(status_3)

            status_4 = SystemStatus(
                status_id = 4,
                status_description = "Stolen",
            )
            db.add(status_4)

            status_5 = SystemStatus(
                status_id = 5,
                status_description = "BOS",
            )
            db.add(status_5)

            status_6 = SystemStatus(
                status_id = 6,
                status_description = "Working",
            )
            db.add(status_6)


            db.commit()

            logging.info("Default Statuses added.")
        else:
            logging.info("Statuses already exists.")

    except Exception as e:
        logging.error(f"Error in creating default Statuses: {str(e)}")
        db.rollback()
    finally:
        db.close()


# This function creates default parishes in the database
def default_parishes():

    db: Session = SessionLocal()

    try:

        default_parishes = db.query(Parishes).first()

        if not default_parishes:
            logging.info("Creating default parishes ...")

            parish_1 = Parishes(
                parish_id = 1,
                parish_name = "Clarendon",
            )
            db.add(parish_1)

            parish_2 = Parishes(
                parish_id = 2,
                parish_name = "Hanover",
            )
            db.add(parish_2)

            parish_3 = Parishes(
                parish_id = 3,
                parish_name = "Kingston and Saint Andrew",
            )
            db.add(parish_3)

            parish_4 = Parishes(
                parish_id = 4,
                parish_name = "Manchester",
            )
            db.add(parish_4)

            parish_5 = Parishes(
                parish_id = 5,
                parish_name = "Portland",
            )
            db.add(parish_5)

            parish_6 = Parishes(
                parish_id = 6,
                parish_name = "Saint Ann",
            )
            db.add(parish_6)

            parish_7 = Parishes(
                parish_id = 7,
                parish_name = "Saint Catherine",
            )
            db.add(parish_7)

            parish_8 = Parishes(
                parish_id = 8,
                parish_name = "Saint Elizabeth",
            )
            db.add(parish_8)

            parish_9 = Parishes(
                parish_id = 9,
                parish_name = "Saint James",
            )
            db.add(parish_9)

            parish_10 = Parishes(
                parish_id = 10,
                parish_name = "Saint Mary",
            )
            db.add(parish_10)

            parish_11 = Parishes(
                parish_id = 11,
                parish_name = "Saint Thomas",
            )
            db.add(parish_11)

            parish_12 = Parishes(
                parish_id = 12,
                parish_name = "Trelawny",
            )
            db.add(parish_12)

            parish_13 = Parishes(
                parish_id = 13,
                parish_name = "Westmoreland",
            )
            db.add(parish_13)

            db.commit()

            logging.info("Default parishes added.")

        else:
            logging.info("Parishes already exist.")

    except Exception as e:
        logging.error(f"Error in creating default parishes: {str(e)}")
        db.rollback()

    finally:
        db.close()

# This function creates default locations in the database
def default_locations():

    db: Session = SessionLocal()

    try:

        default_locations = db.query(Locations).first()

        if not default_locations:
            logging.info("Creating default locations ...")

            location_1 = Locations(
                location_id = 1,
                location_name = "Head Office - Hope Gardens",
                parish_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_1)

            location_2 = Locations(
                location_id = 2,
                location_name = "PQPI Head Office - Hope Road",
                parish_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_2)

            location_3 = Locations(
                location_id = 3,
                location_name = "VSD Head Office - Hope Road",
                parish_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_3)

            location_4 = Locations(
                location_id = 4,
                location_name = "Library and Museum - Hope Road",
                parish_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_4)

            location_5 = Locations(
                location_id = 5,
                location_name = "ALMD Eastern - Hope Road",
                parish_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_5)

            location_6 = Locations(
                location_id = 6,
                location_name = "One Stop Shop - Newport West",
                parish_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_6)

            location_7 = Locations(
                location_id = 7,
                location_name = "PQPI NMIA Export Complex - Airport Road",
                parish_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_7)

            location_8 = Locations(
                location_id = 8,
                location_name = "Farmer Training Centre - Twickenham Park",
                parish_id = 7,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_8)

            location_9 = Locations(
                location_id = 9,
                location_name = "Bodles R&D Station - Old Harbour",
                parish_id = 7,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_9)

            location_10 = Locations(
                location_id = 10,
                location_name = "VSD St. Catherine Parish Office - Old Harbour",
                parish_id = 7,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_10)

            location_11 = Locations(
                location_id = 11,
                location_name = "VSD Linstead Office - Linstead",
                parish_id = 7,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_11)

            location_12 = Locations(
                location_id = 12,
                location_name = "VSD Clarendon Parish Office - May Pen",
                parish_id = 1,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_12)

            location_13 = Locations(
                location_id = 13,
                location_name = "PQPI Manchester Office - Mandeville",
                parish_id = 4,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_13)

            location_14 = Locations(
                location_id = 14,
                location_name = "VSD Manchester Office - Mandeville",
                parish_id = 4,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_14)

            location_15 = Locations(
                location_id = 15,
                location_name = "VSD St. Elizabeth Office",
                parish_id = 8,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_15)

            location_16 = Locations(
                location_id = 16,
                location_name = "Hounslow R&D Station",
                parish_id = 8,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_16)

            location_17 = Locations(
                location_id = 17,
                location_name = "VSD Westmoreland Office - Landilo",
                parish_id = 13,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_17)

            location_18 = Locations(
                location_id = 18,
                location_name = "VSD Hanover Office",
                parish_id = 2,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_18)

            location_19 = Locations(
                location_id = 19,
                location_name = "VSD Western Office - Catherine Hall Montego Bay",
                parish_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_19)

            location_20 = Locations(
                location_id = 20,
                location_name = "Montpellier R&D Station - Montpellier District",
                parish_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_20)

            location_21 = Locations(
                location_id = 21,
                location_name = "PQPI SIA Export Complex - Montego Bay",
                parish_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_21)

            location_22 = Locations(
                location_id = 22,
                location_name = "VSD Trelawny Parish Office - Falmouth",
                parish_id = 12,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_22)

            location_23 = Locations(
                location_id = 23,
                location_name = "VSD St. Ann Parish Office - St. Ann Bay",
                parish_id = 6,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_23)

            location_24 = Locations(
                location_id = 24,
                location_name = "PQPI St. Ann - Ocho Rios",
                parish_id = 6,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_24)

            location_25 = Locations(
                location_id = 25,
                location_name = "Eltham Training Centre - Eltham",
                parish_id = 6,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_25)

            location_26 = Locations(
                location_id = 26,
                location_name = "Orange River R&D Station - Orange River",
                parish_id = 10,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_26)

            location_27 = Locations(
                location_id = 27,
                location_name = "VSD St. Mary Parish Office - Orange River",
                parish_id = 10,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_27)

            location_28 = Locations(
                location_id = 28,
                location_name = "Castleton Gardens - Castleton",
                parish_id = 10,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_28)

            location_29 = Locations(
                location_id = 29,
                location_name = "VSD Portland Parish Office - Port Antonio",
                parish_id = 5,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_29)

            location_30 = Locations(
                location_id = 30,
                location_name = "PQPI Portland Office - Port Antonio",
                parish_id = 5,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_30)

            location_31 = Locations(
                location_id = 31,
                location_name = "Bath Public Gardens - Bath",
                parish_id = 11,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_31)

            location_32 = Locations(
                location_id = 32,
                location_name = "VSD St. Thomas Parish Office - Morant Bay",
                parish_id = 11,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_32)

            location_33 = Locations(
                location_id = 33,
                location_name = "ALMD",
                parish_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(location_32)

            db.commit()

            logging.info("Default locations added.")

        else:
            logging.info("Locations already exist.")

    except Exception as e:
        logging.error(f"Error in creating default locations: {str(e)}")
        db.rollback()

    finally:
        db.close()

# This function creates default location types in the database
def default_location_types():

    db: Session = SessionLocal()

    try:

        default_location_types = db.query(LocationTypes).first()

        if not default_location_types:
            logging.info("Creating default location types ...")

            location_type_1 = LocationTypes(
                ltype_id = 1,
                ltype_name = "Ministry",
            )
            db.add(location_type_1)

            location_type_2 = LocationTypes(
                ltype_id = 2,
                ltype_name = "Agency",
            )
            db.add(location_type_2)

            location_type_3 = LocationTypes(
                ltype_id = 3,
                ltype_name = "Department/Division",
            )
            db.add(location_type_3)

            db.commit()

            logging.info("Default location types added.")

        else:
            logging.info("Location types already exist.")

    except Exception as e:
        logging.error(f"Error in creating default location types: {str(e)}")
        db.rollback()

    finally:
        db.close()

# This function creates default divisions in the database
def default_divisions():

    db: Session = SessionLocal()

    try:

        default_divisions = db.query(Divisions).first()

        if not default_divisions:
            logging.info("Creating default divisions ...")

            division_1 = Divisions(
                division_id = 3,
                division_name = "Executive Office",
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(division_1)

            division_2 = Divisions(
                division_id = 4,
                division_name = "Corporate Services",
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(division_2)

            division_3 = Divisions(
                division_id = 5,
                division_name = "Technical Services Division ",
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(division_3)

            db.commit()

            logging.info("Default divisions added.")

        else:
            logging.info("Divisions already exist.")

    except Exception as e:
        logging.error(f"Error in creating default divisions: {str(e)}")
        db.rollback()

    finally:
        db.close()

from datetime import date

# This function creates default branches in the database
def default_branches():

    db: Session = SessionLocal()

    try:

        default_branches = db.query(Branches).first()

        if not default_branches:
            logging.info("Creating default branches ...")

            branch_1 = Branches(
                branch_id = 1,
                branch_name = "Office of the Minister",
                division_id = 3,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_1)

            branch_2 = Branches(
                branch_id = 2,
                branch_name = "Officer of the Minister of State",
                division_id = 3,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_2)

            branch_3 = Branches(
                branch_id = 3,
                branch_name = "Office of the PS",
                division_id = 3,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_3)

            branch_4 = Branches(
                branch_id = 4,
                branch_name = "Office of CTD Technical Service",
                division_id = 3,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_4)

            branch_5 = Branches(
                branch_id = 5,
                branch_name = "Office of CTD Special Project",
                division_id = 3,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_5)

            branch_6 = Branches(
                branch_id = 6,
                branch_name = "Office of CTD Policy and Plannin",
                division_id = 3,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_6)

            branch_7 = Branches(
                branch_id = 7,
                branch_name = "ICT - Office of the Director",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_7)

            branch_8 = Branches(
                branch_id = 8,
                branch_name = "ICT - Technical and User Support",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_8)

            branch_9 = Branches(
                branch_id = 9,
                branch_name = "ICT - Application Development",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_9)

            branch_10 = Branches(
                branch_id = 10,
                branch_name = "ICT - ICT Infrastructure Services",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_10)

            branch_11 = Branches(
                branch_id = 11,
                branch_name = "ICT - ICT Security",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_11)

            branch_12 = Branches(
                branch_id = 12,
                branch_name = "FPMD - Office of the Director",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_12)

            branch_13 = Branches(
                branch_id = 13,
                branch_name = "FPMD - Office Services",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_13)

            branch_14 = Branches(
                branch_id = 14,
                branch_name = "FPMD - Energy, safety and security",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_14)

            branch_15 = Branches(
                branch_id = 15,
                branch_name = "Procurement",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_15)

            branch_16 = Branches(
                branch_id = 16,
                branch_name = "HRMD - HRM Info Record",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_16)

            branch_17 = Branches(
                branch_id = 17,
                branch_name = "HRMD - HRM Staffing",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_17)

            branch_18 = Branches(
                branch_id = 18,
                branch_name = "HRMD - HRM OD",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_18)

            branch_19 = Branches(
                branch_id = 19,
                branch_name = "HRMD - HRM Benefit",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_19)

            branch_20 = Branches(
                branch_id = 20,
                branch_name = "HRMD - HRM IR",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_20)

            branch_21 = Branches(
                branch_id = 21,
                branch_name = "HRMD - HRD",
                division_id = 4,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_21)

            branch_22 = Branches(
                branch_id = 22,
                branch_name = "Research and Development Division",
                division_id = 5,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_22)

            branch_23 = Branches(
                branch_id = 23,
                branch_name = "PQPI Branch",
                division_id = 5,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_23)

            branch_24 = Branches(
                branch_id = 24,
                branch_name = "VSD Branch",
                division_id = 5,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_24)

            branch_25 = Branches(
                branch_id = 25,
                branch_name = "ALMD Branch",
                division_id = 5,
                added_by = None,
                date_added = date(2026, 11, 4),
            )
            db.add(branch_25)

            db.commit()

            logging.info("Default branches added.")

        else:
            logging.info("Branches already exist.")

    except Exception as e:
        logging.error(f"Error in creating default branches: {str(e)}")
        db.rollback()

    finally:
        db.close()

# This function creates default units in the database
def default_units():

    db: Session = SessionLocal()

    try:

        default_units = db.query(Units).first()

        if not default_units:
            logging.info("Creating default units ...")

            # VSD Head Office - Hope Road
            unit_1 = Units(
                unit_id = 1,
                unit_name = "Admin",
                location_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_1)

            unit_2 = Units(
                unit_id = 2,
                unit_name = "Permits",
                location_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_2)

            unit_3 = Units(
                unit_id = 3,
                unit_name = "Accounts",
                location_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_3)

            unit_4 = Units(
                unit_id = 4,
                unit_name = "VEPHFS",
                location_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_4)

            unit_5 = Units(
                unit_id = 5,
                unit_name = "Residue & Bacterial Lab",
                location_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_5)

            unit_6 = Units(
                unit_id = 6,
                unit_name = "Bio-Chem Lab",
                location_id = 3,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_6)

            # ALMD Eastern - Hope Road
            unit_7 = Units(
                unit_id = 7,
                unit_name = "Admin",
                location_id = 5,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_7)

            unit_8 = Units(
                unit_id = 8,
                unit_name = "Accounts",
                location_id = 5,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_8)

            unit_9 = Units(
                unit_id = 9,
                unit_name = "Mapping Unit",
                location_id = 5,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_9)

            unit_10 = Units(
                unit_id = 10,
                unit_name = "Planning Unit",
                location_id = 5,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_10)

            unit_11 = Units(
                unit_id = 11,
                unit_name = "Soil Lab",
                location_id = 5,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_11)

            # Bodles R&D Station - Old Harbour
            unit_12 = Units(
                unit_id = 12,
                unit_name = "Apiculture",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_12)

            unit_13 = Units(
                unit_id = 13,
                unit_name = "Crop Research",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_13)

            unit_14 = Units(
                unit_id = 14,
                unit_name = "Projects",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_14)

            unit_15 = Units(
                unit_id = 15,
                unit_name = "Dairy",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_15)

            unit_16 = Units(
                unit_id = 16,
                unit_name = "PQ",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_16)

            unit_17 = Units(
                unit_id = 17,
                unit_name = "Customer Service",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_17)

            unit_18 = Units(
                unit_id = 18,
                unit_name = "Nematology",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_18)

            unit_19 = Units(
                unit_id = 19,
                unit_name = "Entomology",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_19)

            unit_20 = Units(
                unit_id = 20,
                unit_name = "Station Management",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_20)

            unit_21 = Units(
                unit_id = 21,
                unit_name = "Livestock",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_21)

            unit_22 = Units(
                unit_id = 22,
                unit_name = "Plant Protection & Pathology",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_22)

            unit_23 = Units(
                unit_id = 23,
                unit_name = "Admin",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_23)

            unit_24 = Units(
                unit_id = 24,
                unit_name = "Library",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_24)

            unit_25 = Units(
                unit_id = 25,
                unit_name = "Accounts",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_25)

            unit_26 = Units(
                unit_id = 26,
                unit_name = "HR",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_26)

            unit_27 = Units(
                unit_id = 27,
                unit_name = "PEQ",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_27)

            unit_28 = Units(
                unit_id = 28,
                unit_name = "Principal Research Director's Office",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_28)

            unit_29 = Units(
                unit_id = 29,
                unit_name = "Nutritions Lab",
                location_id = 9,
                added_by = None,
                date_added = date(2026, 11, 2),
            )
            db.add(unit_29)

            db.commit()

            logging.info("Default units added.")

        else:
            logging.info("Units already exist.")

    except Exception as e:
        logging.error(f"Error in creating default units: {str(e)}")
        db.rollback()

    finally:
        db.close()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
origins = [ ORGIN ]

@asynccontextmanager
async def lifespan(application: FastAPI):
    logging.info("Application start up ...")
    defualt_user()
    default_roles()
    default_statuses()
    default_parishes()
    default_locations()
    default_location_types()
    default_divisions()
    default_branches()
    default_units()

    yield
    logging.info("Application shutting down")

app = FastAPI(
    title="Computer Inventory Backend",
    description="This application contains the backend logic to create, edit, manage and get data related to the Computer Inventory.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# THIS IS THE SECTION THAT DEFINES FUNCTIONS #################################################################
async def get_current_user(db:db_dependency, token: Annotated[str, Depends(oauth2_scheme)]):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        id = payload.get("id")
        firstname = payload.get("firstname")
        lastname = payload.get("lastname")
        if email is None:
            raise credentials_exception
        token_data = TokenData(username=email, )
    except JWTError:
        raise credentials_exception
    user = get_user(db, email=token_data.username)
    if user is  None:
        raise credentials_exception
    return user

user_dependency = Annotated[dict, Depends(get_current_user)]


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_user(db, email: str):
    return db.query(Users).filter(Users.email == email).first()

def get_client(db, email: str):
    return db.query(Clients).filter(Clients.email == email).first()


def authenticate_user(db, username: str, password: str):
    user = get_user(db, username)
    if not user:
        return False
    if not verify_password(password, user.password):
        return False
    return user

# THIS IS THE SECTION THAT DEFINES API'S ####################################################################

@app.post("/create-user/", status_code=status.HTTP_201_CREATED)
async def create_user(user_model: CreateUserRequest, db: Session=Depends(get_db)):
    db_user = get_user(db, user_model.email)
    if db_user:
        raise HTTPException(status_code=400, detail="User already exists")
    user = Users(
            firstname = user_model.firstname,
            lastname = user_model.lastname,
            email = user_model.email,
            password = pwd_context.hash(user_model.password),
            role_id = user_model.role_id,
            active = True,
            date_created = date.today(),
            last_updated = None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "User created successfully"}

@app.post("/change-password/", status_code=status.HTTP_200_OK)
async def change_password(password_set: ChangePasswordRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    user = db.query(Users).filter(Users.email == current_user.email).first()

    if user:
        if verify_password(password_set.old_password, user.password):
            new_hashed_password = get_password_hash(password_set.new_password)
            user.password = new_hashed_password
            db.commit()
            db.refresh(user)
            return {"message": "Password updated successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect password"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    

@app.post("/change-user-password/", status_code=status.HTTP_200_OK)
async def change_user_password(user_password_set: ChangeUserPasswordRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    user = db.query(Users).filter(Users.email == user_password_set.email).first()

    if user:
        new_hashed_password = get_password_hash(user_password_set.new_password)
        user.password = new_hashed_password
        user.last_updated = datetime.now()
        db.commit()
        db.refresh(user)
        return {"message": "Password updated successfully"}
    
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )



@app.post("/token")
async def login_for_access_token(db: db_dependency, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email, "firstname": user.firstname, "lastname": user.lastname, "role": user.role_id}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")

@app.get("/users/me/", response_model=CreateUserRequest)
async def read_users_me(current_user: user_dependency):
    return current_user






######################### SECTION FOR ADDING INFORMATION #######################################

@app.post('/add-workbench/')
def add_workbench_view(current_user: user_dependency, workbench_name: str, client_id: Optional[int] = None,  db: Session=Depends(get_db)):

    workbenchExists = db.query(Workbenches).filter(Workbenches.workbench_name == workbench_name).first()

    if workbenchExists:
        return {"message": "Workbench name is taken"}

    else:
        try:
            workbench_section = Workbenches(
                workbench_name = workbench_name,
                client_id = client_id,
                date_created = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )

            db.add(workbench_section)
            
            db.commit()
            db.refresh(workbench_section)
            return {"message": "Workbench Has Been Created"}


        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))

            
def add_device_view(device: DeviceRequest, current_user: user_dependency, db: Session):

    serialExists = db.query(Devices).filter(Devices.serial_number == device.serial_number).first()

    inventoryExists = None
    if device.inventory_number != None:
        inventoryExists = db.query(Devices).filter(Devices.inventory_number == device.inventory_number).first()
    
    if serialExists:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Serial Number Already Exists",
                "error": "Serial Number Already Exists"
            }
        )

    elif inventoryExists:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Inventory Number Already Exists",
                "error": "Inventory Number Already Exists"
            }
        )  

    else:
        device_section = Devices(
            category = device.category,
            brand = device.brand,
            model = device.model,
            serial_number = device.serial_number,
            inventory_number = device.inventory_number,
            delivery_date = device.delivery_date,
            deployment_date = device.deployment_date,
            bos_date = device.bos_date,
            return_date = device.return_date,
            supplier_name = device.supplier_name,
            device_cost = device.device_cost,
            status_id = device.status_id,
            parish_id = device.parish_id,
            ltype_id = device.ltype_id,
            division_id = device.division_id,
            location_id = device.location_id,
            unit_id = device.unit_id,
            branch_id = device.branch_id,
            workbench_id = device.workbench_id,
            added_by = current_user.firstname + " " + current_user.lastname,
        )

        db.add(device_section)
        db.flush()

        return device_section


@app.post("/add-workbench-with-devices/", status_code=201)
def add_workbench_with_devices(
    payload: WorkbenchRequest,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):

    # STEP 1: Retrieve the authenticated user's full name

    firstname = (current_user.firstname or "").strip()
    lastname = (current_user.lastname or "").strip()

    if not firstname or not lastname:

        raise HTTPException(
            status_code=400,
            detail="Authenticated user's full name is unavailable."
        )

    added_by = f"{firstname} {lastname}"


    # STEP 2: Retrieve the categories being submitted

    categories = [
        device.category
        for device in payload.devices
    ]


    # Ensure exactly one desktop is present

    if categories.count("Desktop") != 1:

        raise HTTPException(
            status_code=400,
            detail="A workbench must contain exactly one desktop."
        )


    # Prevent duplicate categories

    if len(categories) != len(set(categories)):

        raise HTTPException(
            status_code=400,
            detail="Duplicate device categories are not allowed."
        )


    try:

        # STEP 3: Create the workbench

        new_workbench = Workbenches(

            date_created=datetime.now(
                ZoneInfo("America/Jamaica")
            ).date(),

            added_by=added_by

        )

        db.add(new_workbench)

        db.flush()

        workbench_id = new_workbench.workbench_id


        # STEP 4: Create all selected devices

        created_devices = []

        for device in payload.devices:

            new_device = create_device_record(

                db=db,

                device_data=device,

                added_by=added_by,

                workbench_id=workbench_id

            )

            created_devices.append({

                "devices_id": new_device.devices_id,

                "category": new_device.category,

                "serial_number": new_device.serial_number

            })


        # STEP 5: Commit all database records together

        db.commit()


        # STEP 6: Return the result

        return {

            "message": "Workbench created successfully.",

            "workbench_id": workbench_id,

            "devices": created_devices

        }


    except HTTPException:

        db.rollback()

        raise


    except IntegrityError as error:

        db.rollback()

        print("Database integrity error:", error)

        raise HTTPException(
            status_code=409,
            detail="A database constraint was violated. "
                   "Check for duplicate serial numbers or invalid IDs."
        )


    except Exception as error:

        db.rollback()

        print("Error creating workbench:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to create workbench."
        )

@app.post('/add-laptop/')
def add_laptop_view(laptop: LaptopRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **laptop.model_dump(include=DeviceRequest.model_fields.keys())
        )

        device_section = add_device_view(device_data, current_user, db)

        laptop_section = Laptops(
            
            
            hard_disk_capacity_id = laptop.hard_disk_capacity_id,
            memory_capacity_id = laptop.memory_capacity_id,
            warranty_start_date = laptop.warranty_start_date,
            warranty_end_date = laptop.warranty_end_date,
            mac_address = laptop.mac_address,
            manufactured_date = laptop.manufactured_date,
            memory_type = laptop.memory_type,
            operating_system_id = laptop.operating_system_id,
            cpu_type_id = laptop.cpu_type_id,
            processor_speed = laptop.processor_speed,
            processor_type_id = laptop.processor_type_id,
            computer_name = laptop.computer_name,
            microsoft_office_version_id = laptop.microsoft_office_version_id,
            antivirus = laptop.antivirus,
            pdf_reader = laptop.pdf_reader,
            
            devices_id = device_section.devices_id,
        )

        db.add(laptop_section)

        if laptop.comment:
            comment_section = Comments(
                devices_id = device_section.devices_id,
                comment_value = laptop.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )

            db.add(comment_section)

        db.commit()
        db.refresh(laptop_section)

        return {
            "message": "Laptop Has Been Added",
            "devices_id": device_section.devices_id
        }
        
    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Laptop: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Laptop",
                "error": str(e)
            }
        )

@app.post('/add-desktop/')
async def add_desktop_view(desktop: DesktopRequest, current_user: user_dependency, db: Session = Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **desktop.model_dump(include=DeviceRequest.model_fields.keys())
        )

        device_section = add_device_view(device_data, current_user, db)

        desktop_section = Desktops(
            hard_disk_capacity_id=desktop.hard_disk_capacity_id,
            memory_capacity_id=desktop.memory_capacity_id,
            warranty_start_date=desktop.warranty_start_date,
            warranty_end_date=desktop.warranty_end_date,
            mac_address=desktop.mac_address,
            manufactured_date=desktop.manufactured_date,
            memory_type=desktop.memory_type,
            operating_system_id=desktop.operating_system_id,
            cpu_type_id=desktop.cpu_type_id,
            processor_speed=desktop.processor_speed,
            processor_type_id=desktop.processor_type_id,
            computer_name=desktop.computer_name,
            microsoft_office_version_id=desktop.microsoft_office_version_id,
            antivirus=desktop.antivirus,
            form_factor_id=desktop.form_factor_id,
            pdf_reader=desktop.pdf_reader,
            devices_id=device_section.devices_id,
        )

        db.add(desktop_section)


        if desktop.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=desktop.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )

            db.add(comment_section)

        db.commit()
        db.refresh(desktop_section)

        return {
            "message": "Desktop Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise
    
    except Exception as e:
        db.rollback()
        print(f"Error adding Desktop: {e}")
    
        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Desktop",
                "error": str(e)
            }
        )
    
@app.post('/add-server/')
def add_server_view(server: ServerRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **server.model_dump(include=DeviceRequest.model_fields.keys())
        )
        
        device_section = add_device_view(device_data, current_user, db)

        server_section = Servers(
            
            
            hard_disk_capacity_id = server.hard_disk_capacity_id,
            memory_capacity_id = server.memory_capacity_id,
            warranty_start_date = server.warranty_start_date,
            warranty_end_date = server.warranty_end_date,
            mac_address = server.mac_address,
            manufactured_date = server.manufactured_date,
            memory_type = server.memory_type,
            operating_system_id = server.operating_system_id,
            cpu_type_id = server.cpu_type_id,
            processor_speed = server.processor_speed,
            processor_type_id = server.processor_type_id,
            computer_name = server.computer_name,
            microsoft_office_version_id = server.microsoft_office_version_id,
            antivirus = server.antivirus,
            form_factor_id = server.form_factor_id,
            raid_type_id = server.raid_type_id,
            number_of_hard_drives = server.number_of_hard_drives,
            number_of_power_supplies = server.number_of_power_supplies,
            pdf_reader = server.pdf_reader,
            
            devices_id = device_section.devices_id,
        )

        db.add(server_section)

        if server.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=server.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(server_section)

        return {
            "message": "Server Has Been Added",
            "devices_id": device_section.devices_id
        }
        
    except HTTPException:
        db.rollback()
        raise
    
    except Exception as e:
        db.rollback()
        print(f"Error adding Server: {e}")
    
        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Server",
                "error": str(e)
            }
        )

@app.post('/add-tablet/')
def add_tablet_view(data: AddTabletRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:

        device_data = DeviceRequest(
            **data.tablet.model_dump(include=DeviceRequest.model_fields.keys())
        )
        
        device_section = add_device_view(device_data, current_user, db)

        tablet_section = Tablets(
            
            hard_disk_capacity_id = data.tablet.hard_disk_capacity_id,
            memory_capacity_id = data.tablet.memory_capacity_id,
            warranty_start_date = data.tablet.warranty_start_date,
            warranty_end_date = data.tablet.warranty_end_date,
            device_size = data.tablet.device_size,
            operating_system_id = data.tablet.operating_system_id,
            imei_number = data.tablet.imei_number,
            version = data.tablet.version,

            devices_id = device_section.devices_id,
        )

        db.add(tablet_section)

        if data.bag:
            bag_section = Bags(
                bag_type_id = data.bag.bag_type_id,
                bag_brand = data.bag.bag_brand,
                bag_model = data.bag.bag_model,
                bag_ministry_number = data.bag.bag_ministry_number,
                bag_fabric_type_id = data.bag.bag_fabric_type_id,
                bag_delivery_date = data.bag.bag_delivery_date,
                bag_assignment_date = data.bag.bag_assignment_date,
                bag_status_id = data.bag.bag_status_id,
                bag_bos_date = data.bag.bag_bos_date,

                devices_id = device_section.devices_id,
            )

            db.add(bag_section)
        
        if data.adapter:
            adapter_section = Adapters(
                adapter_serial_number = data.adapter.adapter_serial_number,
                adapter_brand = data.adapter.adapter_brand,
                adapter_model = data.adapter.adapter_model,
                adapter_ministry_number = data.adapter.adapter_ministry_number,
                adapter_delivery_date = data.adapter.adapter_delivery_date,
                adapter_assignment_date = data.adapter.adapter_assignment_date,
                adapter_status_id = data.adapter.adapter_status_id,
                adapter_bos_date = data.adapter.adapter_bos_date,

                devices_id = device_section.devices_id,
            )

            db.add(adapter_section)

        if data.tablet.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=data.tablet.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(tablet_section)


        return {
            "message": "Tablet Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Tablet: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Tablet",
                "error": str(e)
            }
        )

@app.post('/add-mouse-keyboard/')
def add_mouse_keyboard_view(mouse_keyboard: MouseKeyboardRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **mouse_keyboard.model_dump(include=DeviceRequest.model_fields.keys())
        )
    
        device_section = add_device_view(device_data, current_user, db)

        mouse_keyboard_section = MouseKeyboards(
            connection_type_id = mouse_keyboard.connection_type_id,
            devices_id = device_section.devices_id,
        )

        db.add(mouse_keyboard_section)

        if mouse_keyboard.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=mouse_keyboard.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(mouse_keyboard_section)

        return {
            "message": "Mouse/Keyboard Has Been Added",
            "devices_id": device_section.devices_id
        }
    
    except HTTPException:
        db.rollback()
        raise
    
    except Exception as e:
        db.rollback()
        print(f"Error adding Mouse/Keyboard: {e}")
    
        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Mouse/Keyboard",
                "error": str(e)
            }
        )
    
@app.post('/add-scanner/')
def add_scanner_view(scanner: ScannerRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:

        device_data = DeviceRequest(
            **scanner.model_dump(include=DeviceRequest.model_fields.keys())
        )
    
        device_section = add_device_view(device_data, current_user, db)

        scanner_section = Scanners(
            mac_address = scanner.mac_address,
            ip_address = scanner.ip_address,
            connection_type_id = scanner.connection_type_id,
            devices_id = device_section.devices_id,
        )

        db.add(scanner_section)

        if scanner.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=scanner.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(scanner_section)

        return {
            "message": "Scanner Has Been Added",
            "devices_id": device_section.devices_id
        }
    
    except HTTPException:
        db.rollback()
        raise
    
    except Exception as e:
        db.rollback()
        print(f"Error adding Scanner: {e}")
    
        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Scanner",
                "error": str(e)
            }
        )
    
@app.post('/add-surge-protector/')
def add_surge_protector_view(surge_protector: SurgeProtectorRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:

        device_data = DeviceRequest(
            **surge_protector.model_dump(include=DeviceRequest.model_fields.keys())
        )
    
        device_section = add_device_view(device_data, current_user, db)

        surge_protector_section = SurgeProtectors(
            
            number_of_outlets = surge_protector.number_of_outlets,
            devices_id = device_section.devices_id,
        )

        db.add(surge_protector_section)

        if surge_protector.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=surge_protector.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(surge_protector_section)

        return {
            "message": "Surge Protector Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Surge Protector: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Surge Protector",
                "error": str(e)
            }
        )

@app.post('/add-ups/')
def add_ups_view(ups: UPSRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:

        device_data = DeviceRequest(
            **ups.model_dump(include=DeviceRequest.model_fields.keys())
        )
    
        device_section = add_device_view(device_data, current_user, db)

        ups_section = UPS(
            
            number_of_outlets = ups.number_of_outlets,
            devices_id = device_section.devices_id,
        )

        db.add(ups_section)

        if ups.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=ups.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(ups_section)

        return {
            "message": "UPS Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding UPS: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the UPS",
                "error": str(e)
            }
        )
    
@app.post('/add-speaker/')
def add_speaker_view(speaker: SpeakerRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:

        device_data = DeviceRequest(
            **speaker.model_dump(include=DeviceRequest.model_fields.keys())
        )
    
        device_section = add_device_view(device_data, current_user, db)

        speaker_section = Speakers(

            speaker_type_id = speaker.speaker_type_id,
            number_of_speakers = speaker.number_of_speakers,
            
            devices_id = device_section.devices_id,
        )

        db.add(speaker_section)

        if speaker.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=speaker.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(speaker_section)


        return {
            "message": "Speaker Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise
    
    except Exception as e:
        db.rollback()
        print(f"Error adding Speaker: {e}")
    
        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Speaker",
                "error": str(e)
            }
        )

@app.post('/add-webcam/')
def add_webcam_view(webcam: DeviceRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **webcam.model_dump(include=DeviceRequest.model_fields.keys())
        )
        
        device_section = add_device_view(device_data, current_user, db)

        if webcam.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=webcam.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        return {
            "message": "Webcam Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Webcam: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Webcam",
                "error": str(e)
            }
        )

@app.post('/add-other-equipment/')
def add_other_equipment_view(other_equipment: OtherEquipmentRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:

        device_data = DeviceRequest(
            **other_equipment.model_dump(include=DeviceRequest.model_fields.keys())
        )
    
        device_section = add_device_view(device_data, current_user, db)

        other_equipment_section = OtherEquipments(
            equipment_type = other_equipment.equipment_type,
            
            devices_id = device_section.devices_id,
        )

        db.add(other_equipment_section)

        if other_equipment.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=other_equipment.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(other_equipment_section)
        return {
            "message": "Other Equipment Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Other Equipment: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Other Equipment",
                "error": str(e)
            }
        )

@app.post('/add-printer/')
def add_printer_view(printer: PrinterRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **printer.model_dump(include=DeviceRequest.model_fields.keys())
        )
        
        device_section = add_device_view(device_data, current_user, db)

        printer_section = Printers(
            ip_address = printer.ip_address,
            feature_id = printer.feature_id,
            connection_type_id = printer.connection_type_id,
            mac_address = printer.mac_address,
            devices_id = device_section.devices_id,
        )

        db.add(printer_section)

        if printer.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=printer.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()
        db.refresh(printer_section)

        return {
            "message": "Printer Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Printer: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Printer",
                "error": str(e)
            }
        )

@app.post('/add-projector/')
def add_projector_view(projector: DeviceRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:

        device_data = DeviceRequest(
            **projector.model_dump(include=DeviceRequest.model_fields.keys())
        )
        
        device_section = add_device_view(device_data, current_user, db)

        if projector.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=projector.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)

        db.commit()

        return {
            "message": "Projector Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Projector: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Projector",
                "error": str(e)
            }
        )

@app.post('/add-crav-equipment/')
def add_crav_equipment_view(crav_equipment: CRAVEquipmentRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **crav_equipment.model_dump(include=DeviceRequest.model_fields.keys())
        )
    
        device_section = add_device_view(device_data, current_user, db)

        crav_section = CRAVEquipments(
            name = crav_equipment.name,
            ip_address = crav_equipment.ip_address,
            mac_address = crav_equipment.mac_address,
            meeting_room_id = crav_equipment.meeting_room_id,
            crav_equipment_type_id = crav_equipment.crav_equipment_type_id,
            devices_id = device_section.devices_id,
        )

        db.add(crav_section)

        if crav_equipment.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=crav_equipment.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)


        db.commit()
        db.refresh(crav_section)

        return {
            "message": "Conference Room AV Equipment Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding CRAV: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the CRAV",
                "error": str(e)
            }
        )
    
@app.post('/add-network-switch/')
def add_network_switch_view(network_switch: NetworkSwitchRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **network_switch.model_dump(include=DeviceRequest.model_fields.keys())
        )
        
        device_section = add_device_view(device_data, current_user, db)

        network_switch_section = NetworkSwitches(
            warranty_start_date = network_switch.warranty_start_date,
            warranty_end_date = network_switch.warranty_end_date,
            mac_address = network_switch.mac_address,
            number_of_ports = network_switch.number_of_ports,
            device_size = network_switch.device_size,
            firmware_type = network_switch.firmware_type,
            firmware_version = network_switch.firmware_version,
            device_name = network_switch.device_name,
            manufactured_date = network_switch.manufactured_date,
            physical_location = network_switch.physical_location,
            devices_id = device_section.devices_id,
        )

        db.add(network_switch_section)

        if network_switch.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=network_switch.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)


        db.commit()
        db.refresh(network_switch_section)

        return {
            "message": "Network Switch Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Network Switch: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Network Switch",
                "error": str(e)
            }
        )
 
@app.post('/add-monitor/')
def add_monitor_view(monitor: MonitorRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device_data = DeviceRequest(
            **monitor.model_dump(include=DeviceRequest.model_fields.keys())
        )
        
        device_section = add_device_view(device_data, current_user, db)

        monitor_section = Monitors(
            warranty_start_date = monitor.warranty_start_date,
            warranty_end_date = monitor.warranty_end_date,
            manufactured_date = monitor.manufactured_date,
            monitor_size = monitor.monitor_size,
            monitor_type_id = monitor.monitor_type_id,

            devices_id = device_section.devices_id,
        )

        db.add(monitor_section)

        if monitor.comment:
            comment_section = Comments(
                devices_id=device_section.devices_id,
                comment_value=monitor.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )
        
            db.add(comment_section)


        db.commit()
        db.refresh(monitor_section)

        return {
            "message": "Monitor Has Been Added",
            "devices_id": device_section.devices_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error adding Monitor: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the Monitor",
                "error": str(e)
            }
        )


def validate_device_file(file: UploadFile):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG, WEBP and PDF files are allowed."
        )

    file_content = file.file.read(MAX_FILE_SIZE + 1)

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Empty files are not allowed."
        )

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"{file.filename} exceeds the 10 MB file size limit."
        )

    if extension == ".pdf":

        if not file_content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

    else:

        expected_formats = {
            ".jpg": "JPEG",
            ".jpeg": "JPEG",
            ".png": "PNG",
            ".webp": "WEBP"
        }

        try:

            with Image.open(BytesIO(file_content)) as image:

                if image.format != expected_formats[extension]:
                    raise ValueError("Incorrect image format")

                image.verify()

        except Exception:

            raise HTTPException(
                status_code=400,
                detail=f"{file.filename} is not a valid image."
            )

    return extension, file_content

@app.post('/upload-device-files/')
def upload_device_files_view(
    current_user: user_dependency,
    devices_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):

    if current_user.role_id not in [1, 2, 3]:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to upload files."
        )

    device = (
        db.query(Devices)
        .filter(Devices.devices_id == devices_id)
        .with_for_update()
        .first()
    )

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device Not Found"
        )

    existing_files = (
        db.query(DeviceFiles)
        .filter(DeviceFiles.devices_id == devices_id)
        .count()
    )

    if existing_files + len(files) > MAX_DEVICE_FILES:

        raise HTTPException(
            status_code=400,
            detail="A device can only have a maximum of 3 attachments."
        )

    saved_paths = []
    uploaded_files = []

    try:

        device_directory = UPLOAD_DIRECTORY / str(devices_id)

        device_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        for file in files:

            extension, file_content = validate_device_file(file)

            # Generate a unique filename
            unique_filename = f"{uuid.uuid4().hex}{extension}"

            # Physical location of the file
            absolute_file_path = device_directory / unique_filename

            # Relative path stored in PostgreSQL
            relative_file_path = (
                absolute_file_path
                .relative_to(UPLOAD_DIRECTORY)
                .as_posix()
            )

            # Save the actual file to the computer
            saved_paths.append(absolute_file_path)

            with open(absolute_file_path, "xb") as destination:

                destination.write(file_content)

            # Save file information to PostgreSQL
            device_file = DeviceFiles(
                devices_id=devices_id,
                file_name=Path(
                    file.filename.replace("\\", "/")
                ).name[:255],
                file_path=relative_file_path,
                uploaded_at=datetime.utcnow()
            )

            db.add(device_file)
            db.flush()

            uploaded_files.append({
                "file_id": device_file.file_id,
                "file_name": device_file.file_name,
                "file_path": device_file.file_path
            })

        db.commit()

        return {
            "message": "Device files uploaded successfully",
            "files": uploaded_files
        }

    except HTTPException:

        db.rollback()

        for path in saved_paths:
            path.unlink(missing_ok=True)

        raise

    except Exception:

        db.rollback()

        for path in saved_paths:
            path.unlink(missing_ok=True)

        logging.exception("Error uploading device files")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while uploading device files."
        )

    finally:

        for file in files:
            file.file.close()



@app.post("/add-client/", status_code=status.HTTP_201_CREATED)
async def add_client_view(client_model: CreateClientRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    nameExists = db.query(Clients).filter(Clients.firstname == client_model.firstname, Clients.lastname == client_model.lastname).first()
    emailExists = db.query(Clients).filter(Clients.email == client_model.email).first()

    if nameExists or emailExists:
        return {"message": "Client Already Exists"}
    else:
        client = Clients(
                firstname = client_model.firstname,
                lastname = client_model.lastname,
                email = client_model.email,
                phone_number = client_model.phone_number,
                position = client_model.position,
                parish_id = client_model.parish_id,
                ltype_id = client_model.ltype_id,
                location_id = client_model.location_id,
                division_id = client_model.division_id,
                branch_id = client_model.branch_id,
                unit_id = client_model.unit_id,
                date_created = date.today(),
                added_by = current_user.firstname + " " + current_user.lastname,
        )
        db.add(client)
        db.commit()
        db.refresh(client)
        return {"message": "Client created successfully"}

@app.post('/add-comments/')
def add_comments_view(comment: CommentCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        device = db.query(Devices).filter(Devices.devices_id == comment.id).first()
        
        if device:
            new_comment = Comments(
                devices_id = comment.id,
                comment_value = comment.comment,
                created_at = datetime.now(),
                added_by = current_user.firstname + " " + current_user.lastname,
            )

            db.add(new_comment)
            db.commit()
            db.refresh(new_comment)
            return {"message": "Comment Has Been Added"}
        else:
            return {"message": "Comment Not Found"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post('/add-status/')
def add_status_view(status: StatusCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_status = SystemStatus(
            status_description = status.status,
        )

        db.add(new_status)
        db.commit()
        db.refresh(new_status)
        return {"message": "Status Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post('/add-division/')
def add_division_view(division: DivisionCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_division = Divisions(
            division_name = division.division,
            added_by = current_user.firstname + " " + current_user.lastname,
        )

        db.add(new_division)
        db.commit()
        db.refresh(new_division)
        return {"message": "Division Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post('/add-cpu-type/')
def add_cpu_type_view(cpu_type: CPUTypeCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_cpu_type = CPUTypes(
            cpu_type_description = cpu_type.cpu_type,
        )

        db.add(new_cpu_type)
        db.commit()
        db.refresh(new_cpu_type)
        return {"message": "CPU Type Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post('/add-raid-type/')
def add_raid_type_view(raid_type: RaidTypeCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_raid_type = RaidTypes(
            raid_type_description = raid_type.raid_type,
        )

        db.add(new_raid_type)
        db.commit()
        db.refresh(new_raid_type)
        return {"message": "Raid Type Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
 
@app.post('/add-connection-type/')
def add_connection_type_view(ctype: ConnectionTypeCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_ctype = ConnectionTypes(
            ctype_description = ctype.ctype,
        )

        db.add(new_ctype)
        db.commit()
        db.refresh(new_ctype)
        return {"message": "Connection Type Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post('/add-printer-feature/')
def add_printer_feature_view(printer_feature: PrinterFeatureCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_printer_feature = PrinterFeatures(
            feature_description = printer_feature.printer_feature,
        )

        db.add(new_printer_feature)
        db.commit()
        db.refresh(new_printer_feature)
        return {"message": "Printer Feature Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post('/add-form-factor/')
def add_form_factor_view(form_factor: FormFactorCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_form_factor = FormFactors(
            form_factor_description = form_factor.form_factor,
        )

        db.add(new_form_factor)
        db.commit()
        db.refresh(new_form_factor)
        return {"message": "Form Factor Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post('/add-meeting-room/')
def add_meeting_room_view(meeting_room: MeetingRoomCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_meeting_room = MeetingRooms(
            meeting_room_description = meeting_room.meeting_room,
        )

        db.add(new_meeting_room)
        db.commit()
        db.refresh(new_meeting_room)
        return {"message": "Meeting Room Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
   
@app.post('/add-monitor-type/')
def add_monitor_type_view(monitor_type: MonitorTypeCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_monitor_type = MonitorTypes(
            monitor_type_description = monitor_type.monitor_type,
        )

        db.add(new_monitor_type)
        db.commit()
        db.refresh(new_monitor_type)
        return {"message": "Monitor Type Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post('/add-monitor-function/')
def add_monitor_function_view(monitor_function: MonitorFunctionCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_monitor_function = MonitorFunctions(
            monitor_function_description = monitor_function.monitor_function,
        )

        db.add(new_monitor_function)
        db.commit()
        db.refresh(new_monitor_function)
        return {"message": "Monitor Function Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post('/add-bag-type/')
def add_bag_type_view(bag_type: BagTypeCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_bag_type = BagTypes(
            bag_type_description = bag_type.bag_type,
        )

        db.add(new_bag_type)
        db.commit()
        db.refresh(new_bag_type)
        return {"message": "Bag Type Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@app.post('/add-bag-fabric-type/')
def add_bag_fabric_type_view(bag_fabric_type: BagFabricTypeCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_bag_fabric_type = BagFabricTypes(
            bag_fabric_type_description = bag_fabric_type.bag_fabric_type,
        )

        db.add(new_bag_fabric_type)
        db.commit()
        db.refresh(new_bag_fabric_type)
        return {"message": "Fabric Type Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post('/add-operating-system/')
def add_operating_system_view(operating_system: OperatingSystemCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_operating_system = OperatingSystems(
            operating_system_description = operating_system.operating_system,
        )

        db.add(new_operating_system)
        db.commit()
        db.refresh(new_operating_system)
        return {"message": "Operating System Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post('/add-memory-capacity/')
def add_memory_capacity_view(memory_capacity: MemoryCapacityCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_memory_capacity = MemoryCapacities(
            memory_capacity_description = memory_capacity.memory_capacity,
        )

        db.add(new_memory_capacity)
        db.commit()
        db.refresh(new_memory_capacity)
        return {"message": "Memory Capacity Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post('/add-hard-disk-capacity/')
def add_hard_disk_capacity_view(hard_disk_capacity: HardDiskCapacityCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_hard_disk_capacity = HardDiskCapacities(
            hard_disk_capacity_description = hard_disk_capacity.hard_disk_capacity,
        )

        db.add(new_hard_disk_capacity)
        db.commit()
        db.refresh(new_hard_disk_capacity)
        return {"message": "Hard Disk Capacity Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post('/add-microsoft-office-version/')
def add_microsoft_office_version_view(microsoft_office_version: MicrosoftOfficeVersionCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_microsoft_office_version = MicrosoftOfficeVersions(
            microsoft_office_version_description = microsoft_office_version.microsoft_office_version,
        )

        db.add(new_microsoft_office_version)
        db.commit()
        db.refresh(new_microsoft_office_version)
        return {"message": "Microsoft Office Version Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post('/add-processor-type/')
def add_processor_type_view(processor_type: ProcessorTypeCreate, current_user: user_dependency, db: Session=Depends(get_db)):
    try:
        new_processor_type = ProcessorTypes(
            processor_type_description = processor_type.processor_type,
        )

        db.add(new_processor_type)
        db.commit()
        db.refresh(new_processor_type)
        return {"message": "Processor Type Has Been Added"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@app.post('/add-location/')
def add_location_view(
    location: LocationRequest,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    location_name = location.location_name.strip()

    if not location_name:
        raise HTTPException(
            status_code=400,
            detail={"message": "Please Enter a Location Name"}
        )

    parish = db.query(Parishes).filter(
        Parishes.parish_id == location.parish_id
    ).first()

    if parish is None:
        raise HTTPException(
            status_code=404,
            detail={"message": "Parish Not Found"}
        )

    locationExists = db.query(Locations).filter(
        Locations.location_name == location_name,
        Locations.parish_id == location.parish_id
    ).first()

    if locationExists:
        raise HTTPException(
            status_code=400,
            detail={"message": "This Location Is Already In The System"}
        )

    new_location = Locations(
        location_name=location_name,
        parish_id=location.parish_id,
        added_by=current_user.firstname + " " + current_user.lastname,
        date_added=datetime.now(timezone.utc).date()
    )

    db.add(new_location)
    db.commit()
    db.refresh(new_location)

    return {
        "message": "Location Successfully Added"
    }

@app.post('/add-division/')
def add_division_view(
    division: DivisionRequest,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    division_name = division.division_name.strip()

    if not division_name:
        raise HTTPException(
            status_code=400,
            detail={"message": "Please Enter a Division Name"}
        )

    divisionExists = db.query(Divisions).filter(
        Divisions.division_name == division_name
    ).first()

    if divisionExists:
        raise HTTPException(
            status_code=400,
            detail={"message": "This Division Is Already In The System"}
        )

    new_division = Divisions(
        division_name=division_name,
        added_by=current_user.firstname + " " + current_user.lastname,
        date_added=datetime.now(timezone.utc).date()
    )

    db.add(new_division)
    db.commit()
    db.refresh(new_division)

    return {
        "message": "Division Successfully Added"
    }

@app.post('/add-unit/')
def add_unit_view(
    unit: UnitRequest,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    unit_name = unit.unit_name.strip()

    if not unit_name:
        raise HTTPException(
            status_code=400,
            detail={"message": "Please Enter a Unit Name"}
        )

    location = db.query(Locations).filter(
        Locations.location_id == unit.location_id
    ).first()

    if location is None:
        raise HTTPException(
            status_code=404,
            detail={"message": "Location Not Found"}
        )

    unitExists = db.query(Units).filter(
        Units.unit_name == unit_name,
        Units.location_id == unit.location_id
    ).first()

    if unitExists:
        raise HTTPException(
            status_code=400,
            detail={"message": "This Unit Already Exists At This Location"}
        )

    new_unit = Units(
        unit_name=unit_name,
        location_id=unit.location_id,
        added_by=current_user.firstname + " " + current_user.lastname,
        date_added=datetime.now(timezone.utc).date()
    )

    db.add(new_unit)
    db.commit()
    db.refresh(new_unit)

    return {
        "message": "Unit Successfully Added"
    }

@app.post('/add-branch/')
def add_branch_view(
    branch: BranchRequest,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    branch_name = branch.branch_name.strip()

    if not branch_name:
        raise HTTPException(
            status_code=400,
            detail={"message": "Please Enter a Branch Name"}
        )

    division = db.query(Divisions).filter(
        Divisions.division_id == branch.division_id
    ).first()

    if division is None:
        raise HTTPException(
            status_code=404,
            detail={"message": "Division Not Found"}
        )

    branchExists = db.query(Branches).filter(
        Branches.branch_name == branch_name,
        Branches.division_id == branch.division_id
    ).first()

    if branchExists:
        raise HTTPException(
            status_code=400,
            detail={"message": "This Branch Already Exists In This Division"}
        )

    new_branch = Branches(
        branch_name=branch_name,
        division_id=branch.division_id,
        added_by=current_user.firstname + " " + current_user.lastname,
        date_added=datetime.now(timezone.utc).date()
    )

    db.add(new_branch)
    db.commit()
    db.refresh(new_branch)

    return {
        "message": "Branch Successfully Added"
    }

######################### SECTION FOR GETTING INFORMATION #######################################
@app.get('/get-items/')
def get_items_view(
    current_user: user_dependency,
    device_type: Optional[str] = None,
    serial_number: Optional[str] = None,
    inventory_number: Optional[str] = None,
    client: Optional[str] = None,
    status: Optional[str] = None,
    division: Optional[str] = None,
    workbench_id: Optional[int] = None,
    client_id: Optional[int] = None,
    verified: Optional[bool] = None,
    to_delete: Optional[bool] = None,
    has_client: Optional[bool] = None,
    is_bos: Optional[bool] = None,
    db: Session=Depends(get_db)
    ):

    query = (
        db.query(
            Devices, 
            SystemStatus.status_description, 
            Divisions.division_name,
            Locations.location_name,
            Parishes.parish_name,
            LocationTypes.ltype_name,
            Branches.branch_name,
            Clients.firstname,
            Clients.lastname,
        )
        .outerjoin(SystemStatus, Devices.status_id == SystemStatus.status_id)
        .outerjoin(Divisions, Devices.division_id == Divisions.division_id)
        .outerjoin(Locations, Devices.location_id == Locations.location_id)
        .outerjoin(Parishes, Devices.parish_id == Parishes.parish_id)
        .outerjoin(LocationTypes, Devices.ltype_id == LocationTypes.ltype_id)
        .outerjoin(Branches, Devices.branch_id == Branches.branch_id)
        .outerjoin(Clients, Devices.client_id == Clients.client_id)
    )

    if device_type:
        query = query.filter(Devices.category.ilike(f"%{device_type}%"))

    if status:
        query = query.filter(SystemStatus.status_description.ilike(f"%{status}%"))

    if division:
        query = query.filter(Divisions.division_name.ilike(f"%{division}%"))

    if serial_number:
        query = query.filter(Devices.serial_number.ilike(f"%{serial_number}%"))

    if inventory_number:
        query = query.filter(Devices.inventory_number.ilike(f"%{inventory_number}%"))

    if workbench_id:
        query = query.filter(Devices.workbench_id == workbench_id)

    if client_id:
        query = query.filter(Devices.client_id == client_id)

    if verified and verified == True:
        query = query.filter(Devices.verification == False)

    if to_delete and to_delete == True:
        query = query.filter(Devices.pending_delete == True)

    if has_client is not None:
        if has_client:
            query = query.filter(Devices.client_id.is_not(None))
        else:
            query = query.filter(Devices.client_id.is_(None))

    if is_bos is not None:
        if is_bos:
            query = query.filter(Devices.bos_date.is_not(None))
        else:
            query = query.filter(Devices.bos_date.is_(None))
        
    # if filter == "Delivery Date":
    #     parsed_date = datetime.strptime(input, "%Y-%m-%d").date()
    #     query = query.filter(Devices.delivery_date == parsed_date)

    # if filter == "Deployment Date":
    #     parsed_date = datetime.strptime(input, "%Y-%m-%d").date()
    #     query = query.filter(Devices.deployment_date == parsed_date)

    if client:
        query = query.filter(
            or_(
                Clients.firstname.ilike(f"%{client}%"),
                Clients.lastname.ilike(f"%{client}%"),
            )
        )


    rows = query.all()
    result_list = []

    for device, status_description, division_name, location_name, parish_name, ltype_name, branch_name, firstname, lastname in rows:
        client_name = None
        if firstname or lastname:
            client_name = f"{firstname or ''} {lastname or ''}".strip()
        item = {
            "devices_id": device.devices_id,
            "category": device.category,
            "brand": device.brand,
            "model": device.model,
            "serial_number": device.serial_number,
            "inventory_number": device.inventory_number,
            "delivery_date": device.delivery_date,
            "deployment_date": device.deployment_date,
            "status_description": status_description,
            "division_name": division_name,
            "location_name": location_name,
            "parish_name": parish_name,
            "ltype_name": ltype_name,
            "branch_name": branch_name,
            "client_id": device.client_id,
            "client_name": client_name, 
            "verification": device.verification,
            "pending_delete": device.pending_delete,
            "pending_delete_by": device.pending_delete_by,
            "workbench_id": device.workbench_id,
        }
        result_list.append(item)
        print(item)


    return result_list


@app.get('/get-unassigned-items/')
def get__unassigned_items_view(
    current_user: user_dependency, 
    device_type: Optional[str] = None,
    serial_number: Optional[str] = None,
    inventory_number: Optional[str] = None,
    status: Optional[str] = None,
    division: Optional[str] = None,
    db: Session=Depends(get_db)):

    query = (
        db.query(
            Devices, 
            SystemStatus.status_description, 
            Divisions.division_name, 
            Clients.firstname,
            Clients.lastname,
        )
        .outerjoin(SystemStatus, Devices.status_id == SystemStatus.status_id)
        .outerjoin(Divisions, Devices.division_id == Divisions.division_id)
        .outerjoin(Clients, Devices.client_id == Clients.client_id)
    )

    query = query.filter(Devices.client_id == None)

    if device_type:
        query = query.filter(Devices.category.ilike(f"%{device_type}%"))

    if status:
        query = query.filter(SystemStatus.status_description.ilike(f"%{status}%"))

    if division:
        query = query.filter(Divisions.division_name.ilike(f"%{division}%"))

    if serial_number:
        query = query.filter(Devices.serial_number.ilike(f"%{serial_number}%"))

    if inventory_number:
            query = query.filter(Devices.inventory_number.ilike(f"%{inventory_number}%"))


    rows = query.all()
    result_list = []

    for device, status_description, division_name, firstname, lastname in rows:
        client_name = None
        if firstname or lastname:
            client_name = f"{firstname or ''} {lastname or ''}".strip()
        item = {
            "devices_id": device.devices_id,
            "category": device.category,
            "brand": device.brand,
            "model": device.model,
            "serial_number": device.serial_number,
            "inventory_number": device.inventory_number,
            "delivery_date": device.delivery_date,
            "deployment_date": device.deployment_date,
            "status_id": device.status_id,
            "division_id": device.division_id,
            "status_description": status_description,
            "division_name": division_name,
            "client_id": device.client_id,
            "client_name": client_name, 
            "workbench_id": device.workbench_id, 
        }
        result_list.append(item)


    return result_list

@app.get('/get-assigned-items/')
def get_items_view(
    current_user: user_dependency, 
    device_type: Optional[str] = None,
    serial_number: Optional[str] = None,
    inventory_number: Optional[str] = None,
    client: Optional[str] = None,
    status: Optional[str] = None,
    division: Optional[str] = None,
    db: Session=Depends(get_db)):

    query = (
        db.query(
            Devices, 
            SystemStatus.status_description, 
            Divisions.division_name, 
            Clients.firstname,
            Clients.lastname,
        )
        .outerjoin(SystemStatus, Devices.status_id == SystemStatus.status_id)
        .outerjoin(Divisions, Devices.division_id == Divisions.division_id)
        .outerjoin(Clients, Devices.client_id == Clients.client_id)
    )

    query = query.filter(Devices.client_id != None)

    if device_type:
        query = query.filter(Devices.category.ilike(f"%{device_type}%"))

    if status:
        query = query.filter(SystemStatus.status_description.ilike(f"%{status}%"))

    if division:
        query = query.filter(Divisions.division_name.ilike(f"%{division}%"))

    if serial_number:
        query = query.filter(Devices.serial_number.ilike(f"%{serial_number}%"))

    if inventory_number:
            query = query.filter(Devices.inventory_number.ilike(f"%{inventory_number}%"))
        
    # if filter == "Delivery Date":
    #     parsed_date = datetime.strptime(input, "%Y-%m-%d").date()
    #     query = query.filter(Devices.delivery_date == parsed_date)

    # if filter == "Deployment Date":
    #     parsed_date = datetime.strptime(input, "%Y-%m-%d").date()
    #     query = query.filter(Devices.deployment_date == parsed_date)

    if client:
        query = query.filter(
            or_(
                Clients.firstname.ilike(f"%{client}%"),
                Clients.lastname.ilike(f"%{client}%"),
            )
        )


    rows = query.all()
    result_list = []

    for device, status_description, division_name, firstname, lastname in rows:
        client_name = None
        if firstname or lastname:
            client_name = f"{firstname or ''} {lastname or ''}".strip()
        item = {
            "devices_id": device.devices_id,
            "category": device.category,
            "brand": device.brand,
            "model": device.model,
            "serial_number": device.serial_number,
            "inventory_number": device.inventory_number,
            "delivery_date": device.delivery_date,
            "deployment_date": device.deployment_date,
            "status_id": device.status_id,
            "division_id": device.division_id,
            "status_description": status_description,
            "division_name": division_name,
            "client_id": device.client_id,
            "client_name": client_name, 
            "workbench_id": device.workbench_id, 
        }
        result_list.append(item)


    return result_list


@app.get('/get-unassigned-workbenches/')
def get_unassigned_workbenches_view(current_user: user_dependency, workbench_name: Optional[str] = None, db: Session=Depends(get_db)):

    query = (
        db.query(
            Workbenches, 
            Clients.firstname,
            Clients.lastname
        )
        .outerjoin(Clients, Workbenches.client_id == Clients.client_id)
        .filter(Workbenches.client_id == None)
    )

    if workbench_name:
        search = f"%{workbench_name.strip()}%"
        rows = query.filter((Workbenches.workbench_name).ilike(search)).all()

    else:
        rows = query.all()

    result_list = []

    for row in rows:
        print(row.firstname)
        workbench = row[0]

        workbench_data = {
            "workbench_id": workbench.workbench_id,
            "workbench_name": workbench.workbench_name,
            "client_name": (f"{row.firstname} {row.lastname}" if row.firstname is not None and row.lastname is not None else "No Client"),
            "date_created": workbench.date_created,
            "added_by": workbench.added_by,
            
        }

        result_list.append(workbench_data)

    return result_list

@app.get('/get-assigned-workbenches/')
def get_assigned_workbenches_view(
    current_user: user_dependency, 
    workbench_name: Optional[str] = None,
    db: Session=Depends(get_db)):

    query = (
        db.query(
                    Workbenches, 
                    Clients.firstname,
                    Clients.lastname
                )
                .outerjoin(Clients, Workbenches.client_id == Clients.client_id)
                .filter(Workbenches.client_id != None)
            )

    if workbench_name:
        search = f"%{workbench_name.strip()}%"
        rows = query.filter((Workbenches.workbench_name).ilike(search)).all()

    else:
        rows = query.all()

    result_list = []

    for row in rows:
        print(row.firstname)
        workbench = row[0]
        
        workbench_data = {
            "workbench_id": workbench.workbench_id,
            "workbench_name": workbench.workbench_name,
            "client_name": (f"{row.firstname} {row.lastname}" if row.firstname is not None and row.lastname is not None else "No Client"),
            "date_created": workbench.date_created,
            "added_by": workbench.added_by,
        
        }
        
        result_list.append(workbench_data)
        
    return result_list


@app.get('/get-item-sn/')
def get_item_sn_view(serial_number: str, category: str, db: Session=Depends(get_db)):

    BagStatus = aliased(SystemStatus)
    AdapterStatus = aliased(SystemStatus)

    result = (
        db.query(
            Devices,
            SystemStatus.status_description,
            Parishes.parish_name,
            LocationTypes.ltype_name,
            Locations.location_name,
            Divisions.division_name,
            Branches.branch_name,
            Clients,
            Workbenches.workbench_name
        )
        .outerjoin(SystemStatus, Devices.status_id == SystemStatus.status_id)
        .outerjoin(Parishes, Devices.parish_id == Parishes.parish_id)
        .outerjoin(LocationTypes, Devices.ltype_id == LocationTypes.ltype_id)
        .outerjoin(Locations, Devices.location_id == Locations.location_id)
        .outerjoin(Divisions, Devices.division_id == Divisions.division_id)
        .outerjoin(Branches, Devices.branch_id == Branches.branch_id)
        .outerjoin(Clients, Devices.client_id == Clients.client_id)
        .outerjoin(Workbenches, Devices.workbench_id == Workbenches.workbench_id)
    )

    if category == "Laptop":
    
        result = (
            result
            .add_columns(CPUTypes, OperatingSystems, MemoryCapacities, HardDiskCapacities, MicrosoftOfficeVersions, ProcessorTypes, Laptops)
            .outerjoin(Laptops, Devices.devices_id == Laptops.devices_id)
            .outerjoin(CPUTypes, Laptops.cpu_type_id == CPUTypes.cpu_type_id)
            .outerjoin(OperatingSystems, Laptops.operating_system_id == OperatingSystems.operating_system_id)
            .outerjoin(MemoryCapacities, Laptops.memory_capacity_id == MemoryCapacities.memory_capacity_id)
            .outerjoin(HardDiskCapacities, Laptops.hard_disk_capacity_id == HardDiskCapacities.hard_disk_capacity_id)
            .outerjoin(MicrosoftOfficeVersions, Laptops.microsoft_office_version_id == MicrosoftOfficeVersions.microsoft_office_version_id)
            .outerjoin(ProcessorTypes, Laptops.processor_type_id == ProcessorTypes.processor_type_id)
        )

    elif category == "Desktop":

        result = (
            result
            .add_columns(CPUTypes, FormFactors, OperatingSystems, MemoryCapacities, HardDiskCapacities, MicrosoftOfficeVersions, ProcessorTypes, Desktops)
            .outerjoin(Desktops, Devices.devices_id == Desktops.devices_id)
            .outerjoin(CPUTypes, Desktops.cpu_type_id == CPUTypes.cpu_type_id)
            .outerjoin(FormFactors, Desktops.form_factor_id == FormFactors.form_factor_id)
            .outerjoin(OperatingSystems, Desktops.operating_system_id == OperatingSystems.operating_system_id)
            .outerjoin(MemoryCapacities, Desktops.memory_capacity_id == MemoryCapacities.memory_capacity_id)
            .outerjoin(HardDiskCapacities, Desktops.hard_disk_capacity_id == HardDiskCapacities.hard_disk_capacity_id)
            .outerjoin(MicrosoftOfficeVersions, Desktops.microsoft_office_version_id == MicrosoftOfficeVersions.microsoft_office_version_id)
            .outerjoin(ProcessorTypes, Desktops.processor_type_id == ProcessorTypes.processor_type_id)
        )

    elif category == "Server":

        result = (
            result
            .add_columns(CPUTypes, FormFactors, RaidTypes, OperatingSystems, MemoryCapacities, HardDiskCapacities, MicrosoftOfficeVersions, ProcessorTypes, Servers)
            .outerjoin(Servers, Devices.devices_id == Servers.devices_id)
            .outerjoin(CPUTypes, Servers.cpu_type_id == CPUTypes.cpu_type_id)
            .outerjoin(FormFactors, Servers.form_factor_id == FormFactors.form_factor_id)
            .outerjoin(RaidTypes, Servers.raid_type_id == RaidTypes.raid_type_id)
            .outerjoin(OperatingSystems, Servers.operating_system_id == OperatingSystems.operating_system_id)
            .outerjoin(MemoryCapacities, Servers.memory_capacity_id == MemoryCapacities.memory_capacity_id)
            .outerjoin(HardDiskCapacities, Servers.hard_disk_capacity_id == HardDiskCapacities.hard_disk_capacity_id)
            .outerjoin(MicrosoftOfficeVersions, Servers.microsoft_office_version_id == MicrosoftOfficeVersions.microsoft_office_version_id)
            .outerjoin(ProcessorTypes, Servers.processor_type_id == ProcessorTypes.processor_type_id)
        )

    elif category == "Tablet":
        result = (
            result
            .add_columns(Tablets, Bags, Adapters, BagTypes, BagFabricTypes, BagStatus.status_description, AdapterStatus.status_description, OperatingSystems, MemoryCapacities, HardDiskCapacities)
            .outerjoin(Tablets, Devices.devices_id == Tablets.devices_id)
            .outerjoin(Bags, Devices.devices_id == Bags.devices_id)
            .outerjoin(Adapters, Devices.devices_id == Adapters.devices_id)
            .outerjoin(BagTypes, Bags.bag_type_id == BagTypes.bag_type_id)
            .outerjoin(BagFabricTypes, Bags.bag_fabric_type_id == BagFabricTypes.bag_fabric_type_id)
            .outerjoin(BagStatus, Bags.bag_status_id == BagStatus.status_id)
            .outerjoin(AdapterStatus, Adapters.adapter_status_id == AdapterStatus.status_id)
            .outerjoin(OperatingSystems, Tablets.operating_system_id == OperatingSystems.operating_system_id)
            .outerjoin(MemoryCapacities, Tablets.memory_capacity_id == MemoryCapacities.memory_capacity_id)
            .outerjoin(HardDiskCapacities, Tablets.hard_disk_capacity_id == HardDiskCapacities.hard_disk_capacity_id)
        )


    elif (category == "Mouse") or (category == "Keyboard"):
        result = (
            result
            .add_columns(ConnectionTypes, MouseKeyboards)
            .outerjoin(MouseKeyboards, Devices.devices_id == MouseKeyboards.devices_id)
            .outerjoin(ConnectionTypes, MouseKeyboards.connection_type_id == ConnectionTypes.ctype_id)
        )

    elif (category == "Scanner"):
        result = (
            result
            .add_columns(ConnectionTypes, Scanners)
            .outerjoin(Scanners, Devices.devices_id == Scanners.devices_id)
            .outerjoin(ConnectionTypes, Scanners.connection_type_id == ConnectionTypes.ctype_id)
        )

    elif (category == "Surge Protector"):
        result = (
            result
            .add_columns(SurgeProtectors)
            .outerjoin(SurgeProtectors, Devices.devices_id == SurgeProtectors.devices_id)
        )

    elif (category == "UPS"):
        result = (
            result
            .add_columns(UPS)
            .outerjoin(UPS, Devices.devices_id == UPS.devices_id)
        )

    elif (category == "Speaker"):
        result = (
            result
            .add_columns(SpeakerTypes, Speakers)
            .outerjoin(Speakers, Devices.devices_id == Speakers.devices_id)
            .outerjoin(SpeakerTypes, Speakers.speaker_type_id == SpeakerTypes.speaker_type_id)
        )

    elif (category == "Other Equipment"):
        result = (
            result
            .add_columns(OtherEquipments)
            .outerjoin(OtherEquipments, Devices.devices_id == OtherEquipments.devices_id)
        )
        
    elif category == "Printer":
        result = (
            result
            .add_columns(ConnectionTypes, PrinterFeatures, Printers)
            .outerjoin(Printers, Devices.devices_id == Printers.devices_id)
            .outerjoin(ConnectionTypes, Printers.connection_type_id == ConnectionTypes.ctype_id)
            .outerjoin(PrinterFeatures, Printers.feature_id == PrinterFeatures.feature_id)
        )
        
    elif category == "CRAV":
        result = (
            result
            .add_columns(MeetingRooms, CRAVEquipmentTypes, CRAVEquipments)
            .outerjoin(CRAVEquipments, Devices.devices_id == CRAVEquipments.devices_id)
            .outerjoin(MeetingRooms, CRAVEquipments.meeting_room_id == MeetingRooms.meeting_room_id)
            .outerjoin(CRAVEquipmentTypes, CRAVEquipments.crav_equipment_type_id == CRAVEquipmentTypes.crav_equipment_type_id)
        )
    
    elif category == "Network Switch":
        result = (
            result
            .add_columns(NetworkSwitches)
            .outerjoin(NetworkSwitches, Devices.devices_id == NetworkSwitches.devices_id)
        )

    elif category == "Monitor":
        result = (
            result
            .add_columns(MonitorTypes, MonitorFunctions, Monitors)
            .outerjoin(Monitors, Devices.devices_id == Monitors.devices_id)
            .outerjoin(MonitorTypes, Monitors.monitor_type_id == MonitorTypes.monitor_type_id)
            # .outerjoin(MonitorFunctions, Monitors.monitor_function_id == MonitorFunctions.monitor_function_id)
        )

    result = (
        result
        .filter(Devices.serial_number == serial_number)
        .first()
    )
        

    if result:

        # Unpack common device information
        device, status_description, parish_name, ltype_name, location_name, division_name, branch_name, client, workbench_name, *extra = result

        # Unpack category-specific information
        if category == "Laptop":
            cpu_type, operating_system, memory_capacity, hard_disk_capacity, microsoft_office_version, processor_type, laptop = extra

        elif category == "Desktop":
            cpu_type, form_factor, operating_system, memory_capacity, hard_disk_capacity, microsoft_office_version, processor_type, desktop = extra

        elif category == "Server":
            cpu_type, form_factor, raid_type, operating_system, memory_capacity, hard_disk_capacity, microsoft_office_version, processor_type, server = extra

        elif category == "Tablet":
            tablet, bag, adapter, bag_type, bag_fabric_type, bag_status, adapter_status, operating_system, memory_capacity, hard_disk_capacity,  = extra

        elif category in ("Mouse", "Keyboard"):
            connection_type, mouse_keyboard = extra

        elif category == "Scanner":
            connection_type, scanner = extra

        elif category == "Surge Protector":
            surge_protector, = extra

        elif category == "UPS":
            ups, = extra

        elif category == "Speaker":
            speaker_type, speaker = extra

        elif category == "Other Equipment":
            other_equipment, = extra

        elif category == "Printer":
            connection_type, printer_feature, printer = extra

        elif category == "CRAV":
            meeting_room, equipment_type, crav = extra

        elif category == "Network Switch":
            network_switch, = extra

        elif category == "Monitor":
            monitor_types, monitor_functions, monitor = extra

        device_item = {
            "devices_id": device.devices_id,
            "category": device.category,
            "brand": device.brand,
            "model": device.model,
            "serial_number": device.serial_number,
            "inventory_number": device.inventory_number,
            "delivery_date": device.delivery_date,
            "deployment_date": device.deployment_date,
            "status_id": device.status_id,
            "parish_id": device.parish_id,
            "ltype_id": device.ltype_id,
            "location_id": device.location_id,
            "division_id": device.division_id,
            "branch_id": device.branch_id,
            "status_description": status_description if status_description else None,
            "parish_name": parish_name if parish_name else None,
            "ltype_name": ltype_name if ltype_name else None,
            "location_name": location_name if location_name else None,
            "division_name": division_name if division_name else None,
            "branch_name": branch_name if branch_name else None,
            "client_name": client.firstname + " " + client.lastname if client else None,
            "added_by": device.added_by,
            "last_updated_by": device.last_updated_by,
            "last_updated_date": device.last_updated_date,
            "repaired_date": device.repaired_date,
            "bos_date": device.bos_date,
            "bos_by": device.bos_by,
            "deployed_by": device.deployed_by,
            "return_date": device.return_date,
            "supplier_name": device.supplier_name,
            "device_cost": device.device_cost,
            "workbench_id": device.workbench_id,
            "verification": device.verification,
            "verified_by": device.verified_by,
            "pending_delete": device.pending_delete,
            "pending_delete_by": device.pending_delete_by,
            
        }

        if (category == "Laptop"):
            device_item.update({
                "hard_disk_capacity": hard_disk_capacity.hard_disk_capacity_description if hard_disk_capacity else None,
                "memory_capacity": memory_capacity.memory_capacity_description if memory_capacity else None,
                "processor_type": processor_type.processor_type_description if processor_type else None,
                "operating_system": operating_system.operating_system_description if operating_system else None,
                "microsoft_office_version": microsoft_office_version.microsoft_office_version_description if microsoft_office_version else None,
                "processor_speed": laptop.processor_speed,
                "computer_name": laptop.computer_name,
                "mac_address": laptop.mac_address,
                "antivirus": laptop.antivirus,
                "pdf_reader": laptop.pdf_reader,
                "warranty_start_date": laptop.warranty_start_date,
                "warranty_end_date": laptop.warranty_end_date,
                "manufactured_date": laptop.manufactured_date,
                "memory_type": laptop.memory_type,
                "cpu_type": cpu_type.cpu_type_description if cpu_type else None,

            })

        elif (category == "Desktop"):
            device_item.update({
                "hard_disk_capacity": hard_disk_capacity.hard_disk_capacity_description if hard_disk_capacity else None,
                "memory_capacity": memory_capacity.memory_capacity_description if memory_capacity else None,
                "processor_type": processor_type.processor_type_description if processor_type else None,
                "operating_system": operating_system.operating_system_description if operating_system else None,
                "microsoft_office_version": microsoft_office_version.microsoft_office_version_description if microsoft_office_version else None,
                "processor_speed": desktop.processor_speed,
                "computer_name": desktop.computer_name,
                "mac_address": desktop.mac_address,
                "antivirus": desktop.antivirus,
                "pdf_reader": desktop.pdf_reader,
                "warranty_start_date": desktop.warranty_start_date,
                "warranty_end_date": desktop.warranty_end_date,
                "manufactured_date": desktop.manufactured_date,
                "memory_type": desktop.memory_type,
                "cpu_type": cpu_type.cpu_type_description if cpu_type else None,
                "form_factor": form_factor.form_factor_description if form_factor else None
            })

        elif (category == "Server"):
            device_item.update({
                "hard_disk_capacity": hard_disk_capacity.hard_disk_capacity_description if hard_disk_capacity else None,
                "memory_capacity": memory_capacity.memory_capacity_description if memory_capacity else None,
                "processor_type": processor_type.processor_type_description if processor_type else None,
                "operating_system": operating_system.operating_system_description if operating_system else None,
                "microsoft_office_version": microsoft_office_version.microsoft_office_version_description if microsoft_office_version else None,
                "processor_speed": server.processor_speed,
                "computer_name": server.computer_name,
                "mac_address": server.mac_address,
                "antivirus": server.antivirus,
                "pdf_reader": server.pdf_reader,
                "warranty_start_date": server.warranty_start_date,
                "warranty_end_date": server.warranty_end_date,
                "manufactured_date": server.manufactured_date,
                "memory_type": server.memory_type,
                "cpu_type": cpu_type.cpu_type_description if cpu_type else None,
                "form_factor": form_factor.form_factor_description if form_factor else None,
                "raid_type": raid_type.raid_type_description if raid_type else None
            })

        elif (category == "Tablet"):
            device_item.update({
                "hard_disk_capacity": hard_disk_capacity.hard_disk_capacity_description if hard_disk_capacity else None,
                "memory_capacity": memory_capacity.memory_capacity_description if memory_capacity else None,
                "operating_system": operating_system.operating_system_description if operating_system else None,
                "warranty_start_date": tablet.warranty_start_date,
                "warranty_end_date": tablet.warranty_end_date,
                "imei_number": tablet.imei_number,
                "version": tablet.version,
                "device_size": tablet.device_size,

                "bag_exists": True if bag else None,
                "bag_id": bag.bag_id if bag else None,
                "bag_status_id": bag.bag_status_id if bag else None,
                "bag_status": bag_status if bag_status else None,
                "bag_brand": bag.bag_brand if bag else None,
                "bag_model": bag.bag_model if bag else None,
                "bag_ministry_number": bag.bag_ministry_number if bag else None,
                "bag_delivery_date": bag.bag_delivery_date if bag else None,
                "bag_assignment_date": bag.bag_assignment_date if bag else None,
                "bag_bos_date": bag.bag_bos_date if bag else None,
                "bag_type_id": bag_type.bag_type_id if bag_type else None,
                "bag_type": bag_type.bag_type_description if bag_type else None,
                "bag_fabric_type_id": bag_fabric_type.bag_fabric_type_id if bag_fabric_type else None,
                "bag_fabric_type": bag_fabric_type.bag_fabric_type_description if bag_fabric_type else None,

                "adapter_exists": True if adapter else None,
                "adapter_id": adapter.adapter_id if adapter else None,
                "adapter_status_id": adapter.adapter_status_id if adapter else None,
                "adapter_status": adapter_status if adapter_status else None,
                "adapter_serial_number": adapter.adapter_serial_number if adapter else None,
                "adapter_brand": adapter.adapter_brand if adapter else None,
                "adapter_model": adapter.adapter_model if adapter else None,
                "adapter_ministry_number": adapter.adapter_ministry_number if adapter else None,
                "adapter_delivery_date": adapter.adapter_delivery_date if adapter else None,
                "adapter_assignment_date": adapter.adapter_assignment_date if adapter else None,
                "adapter_bos_date": adapter.adapter_bos_date if adapter else None,
            })

        elif (category == "Mouse") or (category == "Keyboard") or (category == "Scanner"):
            device_item.update({
                "connection_type": connection_type.ctype_description if connection_type else None
            })

        elif (category == "Surge Protector"):
            device_item.update({
                "number_of_outlets": surge_protector.number_of_outlets
            })

        elif (category == "UPS"):
            device_item.update({
                "number_of_outlets": ups.number_of_outlets,
            })

        elif (category == "Speaker"):
            device_item.update({
                "number_of_speakers": speaker.number_of_speakers,
                "speaker_type": speaker_type.speaker_type_description if speaker_type else None
            })

        elif (category == "Other Equipment"):
            device_item.update({
                "equipment_type": other_equipment.equipment_type,
            })

        elif (category == "Printer"):
            device_item.update({
                "ip_address": printer.ip_address,
                "feature": printer_feature.feature_description if printer_feature else None,
                "connection_type": connection_type.ctype_description if connection_type else None,
            })

        elif (category == "CRAV"):
            device_item.update({
                "name": crav.name,
                "ip_address": crav.ip_address,
                "mac_address": crav.mac_address,
                "meeting_room": meeting_room.meeting_room_description if meeting_room else None,
                "equipment_type": equipment_type.crav_equipment_type_description if equipment_type else None,
            })

        elif (category == "Network Switch"):
            device_item.update({
                "warranty_start_date": network_switch.warranty_start_date,
                "warranty_end_date": network_switch.warranty_end_date,
                "mac_address": network_switch.mac_address,
                "device_size": network_switch.device_size,
                "firmware_type": network_switch.firmware_type,
                "firmware_version": network_switch.firmware_version,
                "device_name": network_switch.device_name,
                "manufactured_date": network_switch.manufactured_date,
                "physical_location": network_switch.physical_location
            })

        elif (category == "Monitor"):
            device_item.update({
                "warranty_start_date": monitor.warranty_start_date,
                "warranty_end_date": monitor.warranty_end_date,                
                "manufactured_date": monitor.manufactured_date,
                "monitor_size": monitor.monitor_size,
                "monitor_type": monitor_types.monitor_type_description if monitor_types else None,
                # "monitor_function": monitor_functions.monitor_function_description if monitor_functions else None
            })
        
        return device_item
    
    else:
        return {"message": "Category not supported"}

@app.get('/get-serial-numbers/')
def get_serial_numbers(
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    try:
        serial_numbers = db.query(Devices.serial_number).distinct().order_by(
            Devices.serial_number
        ).all()

        return [item.serial_number for item in serial_numbers]

    except Exception as e:
        print(f"Error retrieving serial numbers: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "Failed to retrieve serial numbers"
            }
        )

@app.get('/get-clients/')
def get_client_view(current_user: user_dependency, name: Optional[str] = None, db: Session=Depends(get_db)):

    if name:
        search = f"%{name.strip()}%"

    query = (
        db.query(
            Clients, 
            Parishes.parish_name,
            Locations.location_name,
            LocationTypes.ltype_name,
            Divisions.division_name,
            Branches.branch_name,
            Units.unit_name
        )
        .outerjoin(Parishes, Clients.parish_id == Parishes.parish_id)
        .outerjoin(Locations, Clients.location_id == Locations.location_id)
        .outerjoin(LocationTypes, Clients.ltype_id == LocationTypes.ltype_id)
        .outerjoin(Divisions, Clients.division_id == Divisions.division_id)
        .outerjoin(Branches, Clients.branch_id == Branches.branch_id)
        .outerjoin(Units, Clients.unit_id == Units.unit_id)
    )

    if name:
        rows = query.filter((Clients.firstname + " " + Clients.lastname).ilike(search)).all()

    else:
        rows = query.all()

    result_list = []

    for row in rows:
        client = row[0]

        client_data = {
            "client_id": client.client_id,
            "firstname": client.firstname,
            "lastname": client.lastname,
            "email": client.email,
            "phone_number": client.phone_number,
            "position": client.position,
            "date_created": client.date_created,
            "last_updated": client.last_updated,
            "added_by": client.added_by,

            "parish_id": client.parish_id,
            "parish_name": row.parish_name,
            "location_id": client.location_id,
            "location_name": row.location_name,
            "ltype_id": client.ltype_id,
            "ltype_name": row.ltype_name,
            "division_id": client.division_id,
            "division_name": row.division_name,
            "branch_id": client.branch_id,
            "branch_name": row.branch_name,
            "unit_id": client.unit_id,
            "unit_name": row.unit_name
        }

        result_list.append(client_data)

    return result_list


@app.get('/get-client/')
def get_client_view(current_user: user_dependency, id:int, db: Session=Depends(get_db)):

    client = (
        db.query(
            Clients,
            Parishes.parish_name,
            LocationTypes.ltype_name,
            Locations.location_name,
            Divisions.division_name,
            Branches.branch_name,
            Units.unit_name
        )
        .outerjoin(Parishes, Clients.parish_id == Parishes.parish_id)
        .outerjoin(LocationTypes, Clients.ltype_id == LocationTypes.ltype_id)
        .outerjoin(Locations, Clients.location_id == Locations.location_id)
        .outerjoin(Divisions, Clients.division_id == Divisions.division_id)
        .outerjoin(Branches, Clients.branch_id == Branches.branch_id)
        .outerjoin(Units, Clients.unit_id == Units.unit_id)
        .filter(Clients.client_id == id)
        .first()
    )

    if client is None:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )

    (client_data, parish_name, ltype_name, location_name, division_name, branch_name, unit_name) = client

    client_dict = {
        "client_id": client_data.client_id,
        "firstname": client_data.firstname,
        "lastname": client_data.lastname,
        "email": client_data.email,
        "phone_number": client_data.phone_number,
        "position": client_data.position,
        "date_created": client_data.date_created,
        "last_updated": client_data.last_updated,

        "parish_id": client_data.parish_id,
        "ltype_id": client_data.ltype_id,
        "location_id": client_data.location_id,
        "division_id": client_data.division_id,
        "branch_id": client_data.branch_id,
        "unit_id": client_data.unit_id,
        
        "parish_name": parish_name,
        "ltype_name": ltype_name,
        "location_name": location_name,
        "division_name": division_name,
        "branch_name": branch_name,
        "unit_name": unit_name
    }

    return client_dict

    

@app.get('/get-client-by-email/')
def get_client_by_email_view(
    email: str,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    client = (
        db.query(Clients)
        .filter(Clients.email == email.strip())
        .first()
    )

    if client is None:
        raise HTTPException(
            status_code=404,
            detail={
                "message": "Client Not Found"
            }
        )

    return client

@app.get('/get-roles/')
def get_roles_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Roles).all()

@app.get('/get-workbenches/')
def get_workbenches_view(current_user: user_dependency, name: Optional[str] = None, db: Session=Depends(get_db)):

    query = (
        db.query(
            Workbenches, 
            Clients.firstname,
            Clients.lastname
        )
        .outerjoin(Clients, Workbenches.client_id == Clients.client_id)
    )

    if name:
        search = f"%{name.strip()}%"
        rows = query.filter((Workbenches.workbench_name).ilike(search)).all()

    else:
        rows = query.all()

    result_list = []

    for row in rows:
        print(row.firstname)
        workbench = row[0]

        workbench_data = {
            "workbench_id": workbench.workbench_id,
            "workbench_name": workbench.workbench_name,
            "client_name": (f"{row.firstname} {row.lastname}" if row.firstname is not None and row.lastname is not None else "No Client"),
            "date_created": workbench.date_created,
            "added_by": workbench.added_by,
            
        }

        result_list.append(workbench_data)

    return result_list

@app.get('/get-workbench-devices/')
def get_workbench_devices_view(current_user: user_dependency, name: Optional[str] = None, db: Session=Depends(get_db)):

    query = (
        db.query(
            Workbenches, 
            Clients.firstname,
            Clients.lastname
        )
        .outerjoin(Clients, Workbenches.client_id == Clients.client_id)
    )

    if name:
        search = f"%{name.strip()}%"
        rows = query.filter((Workbenches.workbench_name).ilike(search)).all()

    else:
        rows = query.all()

    result_list = []

    for row in rows:
        print(row.firstname)
        workbench = row[0]

        workbench_data = {
            "workbench_id": workbench.workbench_id,
            "workbench_name": workbench.workbench_name,
            "client_name": (f"{row.firstname} {row.lastname}" if row.firstname is not None and row.lastname is not None else "No Client"),
            "date_created": workbench.date_created,
            "added_by": workbench.added_by,
            
        }

        result_list.append(workbench_data)

    return result_list


@app.get('/get-users/')
def get_client_view(current_user: user_dependency, name: Optional[str] = None, db: Session=Depends(get_db)):

    if name:
        search = f"%{name.strip()}%"
        query = db.query(Users).filter((Users.firstname + " " + Users.lastname).ilike(search)).all()
        return query
    else:
        return db.query(Users).all()
    
@app.get('/get-statuses/', status_code=status.HTTP_200_OK)
def get_statuses_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(SystemStatus).all()


@app.get('/get-status/')
def get_status_view(status: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isStatus = db.query(SystemStatus).filter(SystemStatus.status_description == status).all()

    if isStatus:
        return True
    else:
        return False

@app.get('/get-cpu-types/')
def get_cpu_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(CPUTypes).all()

@app.get('/get-cpu-type/')
def get_cpu_type_view(cpu_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isCpuType = db.query(CPUTypes).filter(CPUTypes.cpu_type_description == cpu_type).all()

    if isCpuType:
        return True
    else:
        return False

@app.get('/get-connection-types/')
def get_connection_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(ConnectionTypes).all()

@app.get('/get-connection-type/')
def get_connection_type_view(connection_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isConnectionType = db.query(ConnectionTypes).filter(ConnectionTypes.ctype_description == connection_type).all()

    if isConnectionType:
        return True
    else:
        return False

@app.get('/get-printer-features/')
def get_printer_features_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(PrinterFeatures).all()

@app.get('/get-printer-feature/')
def get_printer_feature_view(printer_feature: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isPrinterFeature = db.query(PrinterFeatures).filter(PrinterFeatures.feature_description == printer_feature).all()

    if isPrinterFeature:
        return True
    else:
        return False
    
@app.get('/get-form-factors/')
def get_form_factors_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(FormFactors).all()

@app.get('/get-form-factor/')
def get_form_factor_view(form_factor: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isFormFactor = db.query(FormFactors).filter(FormFactors.form_factor_description == form_factor).all()

    if isFormFactor:
        return True
    else:
        return False

@app.get('/get-raid-types/')
def get_raid_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(RaidTypes).all()

@app.get('/get-raid-type/')
def get_raid_type_view(raid_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isRaidType = db.query(RaidTypes).filter(RaidTypes.raid_type_description == raid_type).all()

    if isRaidType:
        return True
    else:
        return False

@app.get('/get-speaker-types/')
def get_speaker_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(SpeakerTypes).all()

@app.get('/get-meeting-rooms/')
def get_meeting_rooms_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(MeetingRooms).all()

@app.get('/get-meeting-room/')
def get_meeting_room_view(meeting_room: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isMeetingRoom = db.query(MeetingRooms).filter(MeetingRooms.meeting_room_description == meeting_room).all()

    if isMeetingRoom:
        return True
    else:
        return False

@app.get('/get-crav-equipment-types/')
def get_crav_equipment_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(CRAVEquipmentTypes).all()

@app.get('/get-monitor-types/')
def get_monitor_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(MonitorTypes).all()

@app.get('/get-monitor-type/')
def get_monitor_type_view(monitor_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isMonitorType = db.query(MonitorTypes).filter(MonitorTypes.monitor_type_description == monitor_type).all()

    if isMonitorType:
        return True
    else:
        return False

@app.get('/get-monitor-functions/')
def get_monitor_functions_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(MonitorFunctions).all()

@app.get('/get-monitor-function/')
def get_monitor_function_view(monitor_function: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isMonitorFunction = db.query(MonitorFunctions).filter(MonitorFunctions.monitor_function_description == monitor_function).all()

    if isMonitorFunction:
        return True
    else:
        return False
    
@app.get('/get-bag-types/')
def get_bag_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(BagTypes).all()

@app.get('/get-bag-type/')
def get_bag_type_view(bag_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isBagType = db.query(BagTypes).filter(BagTypes.bag_type_description == bag_type).all()

    if isBagType:
        return True
    else:
        return False

@app.get('/get-bag-fabric-types/')
def get_bag_fabric_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(BagFabricTypes).all()

@app.get('/get-bag-fabric-type/')
def get_bag_fabric_type_view(bag_fabric_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isBagFabricType = db.query(BagFabricTypes).filter(BagFabricTypes.bag_fabric_type_description == bag_fabric_type).all()

    if isBagFabricType:
        return True
    else:
        return False

@app.get('/get-operating-systems/')
def get_operating_systems_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(OperatingSystems).all()

@app.get('/get-operating-system/')
def get_operating_system_view(operating_system: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isOperatingSystem = db.query(OperatingSystems).filter(OperatingSystems.operating_system_description == operating_system).all()

    if isOperatingSystem:
        return True
    else:
        return False

@app.get('/get-memory-capacities/')
def get_memories_capacities_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(MemoryCapacities).all()

@app.get('/get-memory-capacity/')
def get_memory_capcity_view(memory_capacity: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isMemoryCapacity = db.query(MemoryCapacities).filter(MemoryCapacities.memory_capacity_description == memory_capacity).all()

    if isMemoryCapacity:
        return True
    else:
        return False

@app.get('/get-hard-disk-capacities/')
def get_hard_disk_capacities_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(HardDiskCapacities).all()


@app.get('/get-hard-disk-capacity/')
def get_hard_disk_capacity_view(hard_disk_capacity: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isHardDiskCapacity = db.query(HardDiskCapacities).filter(HardDiskCapacities.hard_disk_capacity_description == hard_disk_capacity).all()

    if isHardDiskCapacity:
        return True
    else:
        return False

@app.get('/get-microsoft-office-versions/')
def get_microsoft_office_versions_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(MicrosoftOfficeVersions).all()


@app.get('/get-microsoft-office-version/')
def get_microsoft_office_version_view(microsoft_office_version: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isMicrosoftOfficeVersion = db.query(MicrosoftOfficeVersions).filter(MicrosoftOfficeVersions.microsoft_office_version_description == microsoft_office_version).all()

    if isMicrosoftOfficeVersion:
        return True
    else:
        return False

@app.get('/get-processor-types/')
def get_processor_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(ProcessorTypes).all()


@app.get('/get-processor-type/')
def get_processor_type_view(processor_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    isProcessorType = db.query(ProcessorTypes).filter(ProcessorTypes.processor_type_description == processor_type).all()

    if isProcessorType:
        return True
    else:
        return False

@app.get('/get-divisions/')
def get_divisions_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Divisions).all()

@app.get('/get-branches/')
def get_branches_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Branches).all()

@app.get('/get-locations/')
def get_locations_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Locations).all()

@app.get('/get-parishes/')
def get_parishes_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Parishes).all()

@app.get('/get-location-types/')
def get_location_types_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(LocationTypes).all()

@app.get('/get-parish-locations/')
def get_parish_locations_view(current_user: user_dependency, db: Session=Depends(get_db), parish_id: Optional[int] = None):

    if parish_id:
        locations = (
            db.query(Locations)
            .join(Parishes, Parishes.parish_id == Locations.parish_id)
            .filter(Parishes.parish_id == parish_id)
            .all()
        )
    else:
        locations = (
            db.query(Locations).all()
        )

    return locations

@app.get('/get-division-branches/')
def get_division_branches_view(current_user: user_dependency, db: Session=Depends(get_db), division_id: Optional[int] = None):

    if division_id:
        branches = (
            db.query(Branches)
            .join(Divisions, Divisions.division_id == Branches.division_id)
            .filter(Divisions.division_id == division_id)
            .all()
        )
    else:
        branches = (
            db.query(Branches).all()
        )

    return branches

@app.get('/get-parish-divisions/')
def get_parish_divisions_view(current_user: user_dependency, db: Session=Depends(get_db), parish_id: Optional[int] = None):

    if parish_id:
        divisions = (
            db.query(Divisions)
            .join(DivisionLocation, DivisionLocation.division_id == Divisions.division_id)
            .join(Locations, Locations.location_id == DivisionLocation.location_id)
            .join(Parishes, Parishes.parish_id == Locations.parish_id)
            .filter(Parishes.parish_id == parish_id)
            .all()
        )
    
    else:
        divisions = (
            db.query(Divisions).all()
        )

    return divisions

@app.get('/get-location-parish/')
def get_location_parish_view(current_user: user_dependency, db: Session=Depends(get_db), location_id: Optional[int] = None):

    if location_id:
        parish = (
            db.query(Parishes)
            .join(Locations, Parishes.parish_id == Locations.parish_id)
            .filter(Locations.location_id == location_id)
            .all()
        )
    else:
        parish = (
            db.query(Parishes).all()
        )

    return parish

@app.get('/get-location-division/')
def get_location_division_view(current_user: user_dependency, db: Session=Depends(get_db), location_id: Optional[int] = None):
    
    if location_id:
        divisions = (
            db.query(Divisions)
            .join(DivisionLocation, DivisionLocation.division_id == Divisions.division_id)
            .join(Locations, Locations.location_id == DivisionLocation.location_id)
            .filter(Locations.location_id == location_id)
            .all()
        )
    else:
        divisions = (
            db.query(Divisions).all()
        )
    
    return divisions

@app.get('/get-units/')
def get_units_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Units).all()

@app.get('/get-location-units/')
def get_location_units_view(current_user: user_dependency, db: Session=Depends(get_db), location_id: Optional[int] = None):

    if location_id:
        units = (
            db.query(Units)
            .join(Locations, Locations.location_id == Units.location_id)
            .filter(Locations.location_id == location_id)
            .all()
        )
    else:
        units = (
            db.query(Units).all()
        )

    return units



@app.get('/get-comments/')
def get_comments_view(current_user: user_dependency, devices_id: int, db: Session=Depends(get_db)):
    return db.query(Comments).filter(Comments.devices_id == devices_id).order_by(desc(Comments.comment_id)).all()

@app.get('/get-parish-names/')
def get_parish_names_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Parishes).all()

@app.get('/get-location-names/')
def get_location_names_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Locations).all()

@app.get('/get-division-names/')
def get_division_names_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Divisions).all()

@app.get('/get-branch-names/')
def get_branch_names_view(current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Branches).all()

@app.get("/get-all-locations/")
def get_all_locations(db: Session = Depends(get_db)):

    try:
        data = (
            db.query(
                Locations.location_name,
                Devices.category,
                func.count(Devices.devices_id).label("count")
            )
            .join(DivisionLocation, DivisionLocation.location_id == Locations.location_id)
            .join(Divisions, Divisions.division_id == DivisionLocation.division_id)
            .join(Devices, Devices.division_id == Divisions.division_id)
            .group_by(Locations.location_name, Devices.category)
            .all()
        )

        result_map = {}

        for location_name, category, count in data:
            if location_name not in result_map:
                result_map[location_name] = []

            result_map[location_name].append({
                "category": category,
                "count": count
            })

        return [
            {
                "location_name": loc,
                "category_counts": counts
            }
            for loc, counts in result_map.items()
        ]

    except Exception as e:
        print(f"Error fetching location data: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving location data.")


@app.get('/get-items-delivery-date/')
def get_items_delivery_date_view(delivery_date: date, current_user: user_dependency, db: Session=Depends(get_db)):
    return db.query(Devices).filter(Devices.delivery_date > delivery_date).all()



@app.get('/get-device-files/')
def get_device_files_view(
    current_user: user_dependency,
    devices_id: int,
    db: Session = Depends(get_db)
):

    device = (
        db.query(Devices)
        .filter(Devices.devices_id == devices_id)
        .first()
    )

    if not device:

        raise HTTPException(
            status_code=404,
            detail="Device Not Found"
        )

    files = (
        db.query(DeviceFiles)
        .filter(DeviceFiles.devices_id == devices_id)
        .order_by(DeviceFiles.file_id)
        .all()
    )

    return [
        {
            "file_id": file.file_id,
            "devices_id": file.devices_id,
            "file_name": file.file_name,
            "uploaded_at": file.uploaded_at
        }
        for file in files
    ]


@app.get('/get-device-file/')
def get_device_file_view(
    current_user: user_dependency,
    file_id: int,
    db: Session = Depends(get_db)
):

    device_file = (
        db.query(DeviceFiles)
        .filter(DeviceFiles.file_id == file_id)
        .first()
    )

    if not device_file:

        raise HTTPException(
            status_code=404,
            detail="File Not Found"
        )

    file_path = (
        UPLOAD_DIRECTORY / device_file.file_path
    ).resolve()

    # Prevent access outside the upload directory
    if not file_path.is_relative_to(UPLOAD_DIRECTORY):

        raise HTTPException(
            status_code=403,
            detail="Invalid File Path"
        )

    if not file_path.is_file():

        raise HTTPException(
            status_code=404,
            detail="File does not exist on the computer."
        )

    media_type = ALLOWED_FILE_TYPES.get(
        file_path.suffix.lower(),
        "application/octet-stream"
    )

    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=device_file.file_name,
        content_disposition_type="inline",
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store"
        }
    )




######################### SECTION FOR DELETING INFORMATION #######################################
@app.delete('/delete-item/')
def delete_item_view(
    current_user: user_dependency,
    serial_number: str,
    db: Session = Depends(get_db)
):

    if current_user.role_id not in [1, 2]:

        return {
            "message": "Not Authorized To Confirm Delete"
        }

    deleted = (
        db.query(Devices)
        .filter(Devices.serial_number == serial_number)
        .with_for_update()
        .first()
    )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    devices_id = deleted.devices_id

    device_directory = UPLOAD_DIRECTORY / str(devices_id)

    try:

        db.delete(deleted)

        db.commit()

    except Exception:

        db.rollback()

        logging.exception("Failed to delete device")

        raise HTTPException(
            status_code=500,
            detail="Failed to delete device."
        )

    # Remove physical files after successful database deletion
    try:

        if device_directory.exists():

            shutil.rmtree(device_directory)

    except OSError:

        logging.exception(
            f"Failed to remove attachments for device {devices_id}"
        )

    return {
        "message": "Device has been deleted"
    }
        
    
    



@app.delete('/delete-client/')
def delete_client_view(email: str, current_user: user_dependency, db: Session=Depends(get_db)):

    deleted = db.query(Clients).filter(Clients.email == email).first()

    if deleted:
        db.delete(deleted)
        db.commit()
        return {"message": "Client has been deleted"}
    else:
        return "Client Not Found"

@app.delete('/delete-user/')
def delete_user_view(email: str, current_user: user_dependency, db: Session=Depends(get_db)):
    deleted = db.query(Users).filter(Users.email == email).first()

    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")

    
    db.delete(deleted)
    db.commit()

    return {"message": "User has been deleted"}

@app.delete('/delete-workbench/')
def delete_workbench_view(workbench_name: str, current_user: user_dependency, db: Session=Depends(get_db)):
    deleted = db.query(Workbenches).filter(Workbenches.workbench_name == workbench_name).delete()
    db.commit()

    if deleted == 0:
        return {"message": "Workbench not found"}
    
    return {"message": "Workbench has been deleted"}

@app.delete("/delete-status/")
def delete_status_view(
    current_user: user_dependency,
    status: str,
    db: Session = Depends(get_db)
):

    status_record = db.query(SystemStatus).filter(SystemStatus.status_description == status).first()

    if not status_record:
        raise HTTPException(status_code=404, detail="Status not found")

    # Set status to NULL for all devices using this status
    db.query(Devices).filter(Devices.status_id == status_record.status_id).update({Devices.status_id: None})

    db.delete(status_record)
    db.commit()

    return {"message": "Status deleted and devices updated"}

@app.delete("/delete-division/")
def delete_status_view(

    current_user: user_dependency,
    division: str,
    db: Session = Depends(get_db)
):

    division_record = db.query(Divisions).filter(Divisions.division_name == division).first()

    if not division_record:
        raise HTTPException(status_code=404, detail="Division not found")

    # Set status to NULL for all devices using this status
    db.query(Devices).filter(Devices.division_id == division_record.division_id).update({Devices.status_id: None})

    db.delete(division_record)
    db.commit()

    return {"message": "Division deleted and devices updated"}

@app.delete('/delete-cpu-type/')
def delete_status_view(cpu_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    deleted = db.query(CPUTypes).filter(CPUTypes.cpu_type_description == cpu_type).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="CPU Type not found")
    
    return {"message": "Cpu Type has been deleted"}

@app.delete('/delete-raid-type/')
def delete_raid_view(raid_type: str, current_user: user_dependency, db: Session=Depends(get_db)):
    deleted = db.query(RaidTypes).filter(RaidTypes.raid_type_description == raid_type).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Raid Type not found")
    
    return {"message": "Raid Type has been deleted"}

@app.delete('/delete-connection-type/')
def delete_connection_type_view(current_user: user_dependency, ctype: str, db: Session=Depends(get_db)):
    deleted = db.query(ConnectionTypes).filter(ConnectionTypes.ctype_description == ctype).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Connection Type not found")
    
    return {"message": "Connection Type has been deleted"}

@app.delete('/delete-printer-feature/')
def delete_printer_feature_view(current_user: user_dependency, printer_feature: str, db: Session=Depends(get_db)):
    deleted = db.query(PrinterFeatures).filter(PrinterFeatures.feature_description == printer_feature).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Printer Feature not found")
    
    return {"message": "Printer Feature has been deleted"}

@app.delete('/delete-form-factor/')
def delete_form_factor_view(form_factor: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(FormFactors).filter(FormFactors.form_factor_description == form_factor).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Form Factor not found")
    
    return {"message": "Form Factor has been deleted"}

@app.delete('/delete-meeting-room/')
def delete_meeting_room_view(meeting_room: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(MeetingRooms).filter(MeetingRooms.meeting_room_description == meeting_room).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Meeting Room not found")
    
    return {"message": "Meeting Room has been deleted"}

@app.delete('/delete-monitor-type/')
def delete_monitor_type_view(monitor_type: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(MonitorTypes).filter(MonitorTypes.monitor_type_description == monitor_type).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Monitor Type not found")
    
    return {"message": "Monitor Type has been deleted"}

@app.delete('/delete-monitor-function/')
def delete_monitor_function_view(monitor_function: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(MonitorFunctions).filter(MonitorFunctions.monitor_function_description == monitor_function).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Monitor Function not found")
    
@app.delete('/delete-bag-type/')
def delete_bag_type_view(bag_type: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(BagTypes).filter(BagTypes.bag_type_description == bag_type).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Bag Type not found")
    
    return {"message": "Bag Type has been deleted"}

@app.delete('/delete-bag-fabric-type/')
def delete_bag_fabric_type_view(bag_fabric_type: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(BagFabricTypes).filter(BagFabricTypes.bag_fabric_type_description == bag_fabric_type).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Fabric Type not found")
    
    return {"message": "Fabric Type has been deleted"}

@app.delete('/delete-operating-system/')
def delete_operating_system_view(operating_system: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(OperatingSystems).filter(OperatingSystems.operating_system_description == operating_system).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Operating System not found")
    
    return {"message": "Operating System has been deleted"}

@app.delete('/delete-memory-capacity/')
def delete_memory_capacity_view(memory_capacity: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(MemoryCapacities).filter(MemoryCapacities.memory_capacity_description == memory_capacity).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Memory Capacity not found")
    
    return {"message": "Memory Capacity has been deleted"}

@app.delete('/delete-hard-disk-capacity/')
def delete_hard_disk_capacity_view(hard_disk_capacity: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(HardDiskCapacities).filter(HardDiskCapacities.hard_disk_capacity_description == hard_disk_capacity).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Hard Disk Capacity not found")
    
    return {"message": "Hard Disk Capacity has been deleted"}

@app.delete('/delete-microsoft-office-version/')
def delete_microsoft_office_version_view(microsoft_office_version: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(MicrosoftOfficeVersions).filter(MicrosoftOfficeVersions.microsoft_office_version_description == microsoft_office_version).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Microsoft Office Version not found")
    
    return {"message": "Microsoft Office Version has been deleted"}

@app.delete('/delete-processor-type/')
def delete_processor_type_view(processor_type: str, current_user: user_dependency, db: Session=Depends(get_db)):      
    deleted = db.query(ProcessorTypes).filter(ProcessorTypes.processor_type_description == processor_type).delete()
    db.commit()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Processor Type not found")
    
    return {"message": "Processor Type has been deleted"}

@app.delete('/delete-comment/')
def delete_comments_view(current_user: user_dependency, id: int, db: Session=Depends(get_db)):

    deleted = db.query(Comments).filter(Comments.comment_id == id).first()

    if deleted is None:
        return {"message": "Device Not Found"}

    if deleted.added_by != current_user.firstname + " " + current_user.lastname:
        return {"message": "You did not create this comment"}

    else:
        db.delete(deleted)

        db.commit()
        
        return {"message": "Comment has been deleted"}


@app.delete('/delete-location/')
def delete_location_view(
    location_name: str,
    parish_id: int,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    location = db.query(Locations).filter(
        Locations.location_name == location_name.strip(),
        Locations.parish_id == parish_id
    ).first()

    if location is None:
        raise HTTPException(
            status_code=404,
            detail={"message": "This Location Is Not In The System"}
        )

    # Check whether the location contains units
    unitsExist = db.query(Units).filter(
        Units.location_id == location.location_id
    ).first()

    # Check whether devices belong to the location
    devicesExist = db.query(Devices).filter(
        Devices.location_id == location.location_id
    ).first()

    # Check whether clients belong to the location
    clientsExist = db.query(Clients).filter(
        Clients.location_id == location.location_id
    ).first()

    if unitsExist or devicesExist or clientsExist:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Cannot Delete Location Because It Is Currently In Use"
            }
        )

    try:
        db.delete(location)
        db.commit()

        return {
            "message": "Location Has Been Deleted"
        }

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail={
                "message": "Location Is Referenced By Another Record"
            }
        )

@app.delete('/delete-division/')
def delete_division_view(
    division_name: str,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    division = db.query(Divisions).filter(
        Divisions.division_name == division_name.strip()
    ).first()

    if division is None:
        raise HTTPException(
            status_code=404,
            detail={"message": "This Division Is Not In The System"}
        )

    branchesExist = db.query(Branches).filter(
        Branches.division_id == division.division_id
    ).first()

    devicesExist = db.query(Devices).filter(
        Devices.division_id == division.division_id
    ).first()

    clientsExist = db.query(Clients).filter(
        Clients.division_id == division.division_id
    ).first()

    if branchesExist or devicesExist or clientsExist:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Cannot Delete Division Because It Is Currently In Use"
            }
        )

    try:
        db.delete(division)
        db.commit()

        return {
            "message": "Division Has Been Deleted"
        }

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail={
                "message": "Division Is Referenced By Another Record"
            }
        )

@app.delete('/delete-unit/')
def delete_unit_view(
    unit_name: str,
    location_id: int,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    unit = db.query(Units).filter(
        Units.unit_name == unit_name.strip(),
        Units.location_id == location_id
    ).first()

    if unit is None:
        raise HTTPException(
            status_code=404,
            detail={"message": "This Unit Does Not Exist At This Location"}
        )

    devicesExist = db.query(Devices).filter(
        Devices.unit_id == unit.unit_id
    ).first()

    clientsExist = db.query(Clients).filter(
        Clients.unit_id == unit.unit_id
    ).first()

    if devicesExist or clientsExist:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Cannot Delete Unit Because It Is Currently In Use"
            }
        )

    try:
        db.delete(unit)
        db.commit()

        return {
            "message": "Unit Has Been Deleted"
        }

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail={
                "message": "Unit Is Referenced By Another Record"
            }
        )

@app.delete('/delete-branch/')
def delete_branch_view(
    branch_name: str,
    division_id: int,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    branch = db.query(Branches).filter(
        Branches.branch_name == branch_name.strip(),
        Branches.division_id == division_id
    ).first()

    if branch is None:
        raise HTTPException(
            status_code=404,
            detail={"message": "This Branch Does Not Exist In This Division"}
        )

    devicesExist = db.query(Devices).filter(
        Devices.branch_id == branch.branch_id
    ).first()

    clientsExist = db.query(Clients).filter(
        Clients.branch_id == branch.branch_id
    ).first()

    if devicesExist or clientsExist:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Cannot Delete Branch Because It Is Currently In Use"
            }
        )

    try:
        db.delete(branch)
        db.commit()

        return {
            "message": "Branch Has Been Deleted"
        }

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail={
                "message": "Branch Is Referenced By Another Record"
            }
        )



######################### SECTION FOR OTHER INFORMATION #######################################
@app.put('/assign-device/')
def assign_device_view(current_user: user_dependency, device_sn: list[str], client_id: int, workbench: bool = False, db: Session=Depends(get_db)):
    print("Hello World")
    print(device_sn)
    

    try:
        if not device_sn:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "No devices were provided"
                }
            )

        device_sn = list(dict.fromkeys(device_sn))

        client = db.query(Clients).filter(Clients.client_id == client_id).first()
        if not client:
            raise HTTPException(
                status_code=404,
                detail={
                    "message": "Client Not Found"
                }
            )

        workbench_section = None
        assigned_serial_numbers = set()

        if workbench == True:
            workbench_section = Workbenches(
                client_id = client_id,
                date_created = datetime.now().strftime("%Y-%m-%d"),
                added_by = current_user.firstname + " " + current_user.lastname,
                deployment_date = datetime.now().strftime("%Y-%m-%d"),
                deployed_by = current_user.firstname + " " + current_user.lastname,
                last_updated_by = current_user.firstname + " " + current_user.lastname,
                last_updated_date = datetime.now().strftime("%Y-%m-%d")
            )

            db.add(workbench_section)
            db.flush()

            for serial_number in device_sn:
                device = db.query(Devices).filter(Devices.serial_number == serial_number).first()
                if device is None:
                    raise HTTPException(
                        status_code=404,
                        detail={
                            "message": f"Device {serial_number} was not found"
                        }
                    )

                if device.workbench_id is not None:
                    raise HTTPException(
                        status_code=409,
                        detail={
                            "message": "One or more of your devices is already in a workbench"
                        }
                    )
                
                else:
                    device.client_id = client_id
                    device.deployment_date = datetime.now().strftime("%Y-%m-%d")
                    device.status_id = 6
                    device.deployed_by = current_user.firstname + " " + current_user.lastname
                    device.last_updated_by = current_user.firstname + " " + current_user.lastname
                    device.last_updated_date = datetime.now().strftime("%Y-%m-%d")
    
                    device.workbench_id = workbench_section.workbench_id

                    assigned_serial_numbers.add(device.serial_number)


        else:
            for serial_number in device_sn:
                device = db.query(Devices).filter(Devices.serial_number == serial_number).first()

                if device == None:
                    raise HTTPException(
                        status_code=404,
                        detail={
                            "message": "Device Not Found"
                        }
                    )

                if device.workbench_id is not None:
                    device_workbench = db.query(Devices).filter(Devices.workbench_id == device.workbench_id).all()
                    owner_workbench = db.query(Workbenches).filter(Workbenches.workbench_id == device.workbench_id).first()

                    if owner_workbench is None:
                        raise HTTPException(
                            status_code=404,
                            detail={
                                "message": "Workbench Not Found"
                            }
                        )
                    
                    for item in device_workbench:

                        item.client_id = client_id
                        item.deployment_date = datetime.now().strftime("%Y-%m-%d")
                        item.status_id = 6
                        item.deployed_by = current_user.firstname + " " + current_user.lastname
                        item.last_updated_by = current_user.firstname + " " + current_user.lastname
                        item.last_updated_date = datetime.now().strftime("%Y-%m-%d")

                        assigned_serial_numbers.add(item.serial_number)

                    owner_workbench.client_id = client_id
                    owner_workbench.deployment_date = datetime.now().strftime("%Y-%m-%d")
                    owner_workbench.deployed_by = current_user.firstname + " " + current_user.lastname
                    owner_workbench.last_updated_by = current_user.firstname + " " + current_user.lastname
                    owner_workbench.last_updated_date = datetime.now().strftime("%Y-%m-%d")

                else:
                    device.client_id = client_id
                    device.deployment_date = datetime.now().strftime("%Y-%m-%d")
                    device.status_id = 6
                    device.deployed_by = current_user.firstname + " " + current_user.lastname
                    device.last_updated_by = current_user.firstname + " " + current_user.lastname
                    device.last_updated_date = datetime.now().strftime("%Y-%m-%d")

                    assigned_serial_numbers.add(device.serial_number)

        db.commit()
        return {"message": "Devices assigned successfully", "serial_numbers": list(assigned_serial_numbers)}
        
    except HTTPException:
        db.rollback()
        raise
    
    except Exception as e:
        db.rollback()
        print(f"Error Assigning Device: {e}")
    
        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while assigning the device",
                "error": str(e)
            }
        )


    


@app.post('/unassign-item/')
def unassign_item_view(current_user: user_dependency, serial_number: str, db: Session=Depends(get_db)):
    try:
        device = db.query(Devices).filter(Devices.serial_number == serial_number).first()

        if not device:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "No devices were provided"
                }
            )
        
        device.client_id = None
        device.return_date = datetime.now().strftime("%Y-%m-%d")
        device.status_id = 3
        device.last_updated_by = current_user.firstname + " " + current_user.lastname
        device.last_updated_date = datetime.now().strftime("%Y-%m-%d")
        device.workbench_id = None


        db.commit()

        return {"message": "Device has been unassigned from the client"}

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error Assigning Device: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while assigning the device",
                "error": str(e)
            }
        )


@app.post('/unassign-workbench/')
def unassign_workbench_view(current_user: user_dependency, workbench_id: int, db: Session=Depends(get_db)):
    try:
        devices = db.query(Devices).filter(Devices.workbench_id == workbench_id).all()

        if not devices:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "No devices were found"
                }
            )

        unassigned_serial_numbers = []

        for device in devices:
            unassigned_serial_numbers.append(device.serial_number)

            device.client_id = None
            device.return_date = datetime.now().strftime("%Y-%m-%d")
            device.status_id = 3
            device.last_updated_by = current_user.firstname + " " + current_user.lastname
            device.last_updated_date = datetime.now().strftime("%Y-%m-%d")



        db.commit()

        
        return {"message": "Workbench has been unassigned from the client", "serial_numbers": unassigned_serial_numbers}
    
    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print(f"Error Assigning Device: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while assigning the device",
                "error": str(e)
            }
        )

@app.post('/unassign-all-client-devices/')
def unassign_all_client_devices_view(current_user: user_dependency, client_id: int, db: Session=Depends(get_db)):
    
    devices = db.query(Devices).filter(Devices.client_id == client_id).all()

    if not devices:
        raise HTTPException(status_code=404, detail="Devices not found")

    for device in devices:
        device.return_date = datetime.now().strftime("%Y-%m-%d")
        device.client_id = None
        device.last_updated_by = current_user.firstname + " " + current_user.lastname,
        device.last_updated_date = datetime.now().strftime("%Y-%m-%d")
        device.status_id = 3
    
    db.commit()

    return {"message": "Device has been unassigned from the client"}


@app.get("/filter-deployment-date/")
def filter_deployment_date(
    year: Optional[int] = None,
    month: Optional[int] = None,
    quarter: Optional[int] = None,
    current_user: user_dependency = None,
    db: Session = Depends(get_db)
):    
    query = (
        db.query(
            Devices.devices_id,
            Devices.category,
            Devices.brand,
            Devices.model,
            Devices.serial_number,
            Devices.inventory_number,
            Devices.deployment_date,
            Divisions.division_name,
            SystemStatus.status_description,
        )
        .join(Divisions, Devices.division_id == Divisions.division_id)
        .join(SystemStatus, Devices.status_id == SystemStatus.status_id)
    )

    if year is not None:
        query = query.filter(
            extract("year", Devices.deployment_date) == year
        )

    if month is not None:
        query = query.filter(
            extract("month", Devices.deployment_date) == month
        )

    if quarter is not None:
        query = query.filter(
            extract("quarter", Devices.delivery_date) == quarter
        )

    # Execute the query
    results = query.all()

    return [
        {
            "devices_id": r.devices_id,
            "category": r.category,
            "brand": r.brand,
            "model": r.model,
            "serial_number": r.serial_number,
            "inventory_number": r.inventory_number,
            "deployment_date": r.deployment_date,
            "status_description": r.status_description,
            "division_name": r.division_name,
        }
        for r in results
    ]


@app.get("/filter-devices/")
def filter_devices(
    current_user: user_dependency,
    components: Optional[list[str]] = Query(None),
    parishes: Optional[list[str]] = Query(None),
    locations: Optional[list[str]] = Query(None),
    units: Optional[list[int]] = Query(None),
    divisions: Optional[list[str]] = Query(None),
    branches: Optional[list[str]] = Query(None),
    statuses: Optional[list[str]] = Query(None),

    delivery_year: Optional[int] = None,
    delivery_month: Optional[int] = None,
    delivery_quarter: Optional[int] = None,

    deployment_year: Optional[int] = None,
    deployment_month: Optional[int] = None,
    deployment_quarter: Optional[int] = None,

    returned_year: Optional[int] = None,
    returned_month: Optional[int] = None,
    returned_quarter: Optional[int] = None,

    db: Session = Depends(get_db)
):
    query = (
        db.query(
            Devices,
            Clients.firstname,
            Clients.lastname,
            SystemStatus.status_description,
            LocationTypes.ltype_name,
            Locations.location_name,
            Units.unit_name,
            Parishes.parish_name,
            Divisions.division_name,
            Branches.branch_name,
            Workbenches.workbench_name
        )
        .outerjoin(Clients, Devices.client_id == Clients.client_id)
        .outerjoin(SystemStatus, Devices.status_id == SystemStatus.status_id)
        .outerjoin(Parishes, Devices.parish_id == Parishes.parish_id)
        .outerjoin(LocationTypes, Devices.ltype_id == LocationTypes.ltype_id)
        .outerjoin(Locations, Devices.location_id == Locations.location_id)
        .outerjoin(Units, Devices.unit_id == Units.unit_id)
        .outerjoin(Divisions, Devices.division_id == Divisions.division_id)
        .outerjoin(Branches, Devices.branch_id == Branches.branch_id)
        .outerjoin(Workbenches, Devices.workbench_id == Workbenches.workbench_id)
        
    )

    print("Parishes:", parishes, type(parishes))
    print("Statuses:", statuses, type(statuses))

    if components:
        query = query.filter(
            Devices.category.in_(components)
        )

    # Filter by parish
    if parishes:
        query = query.filter(
            Parishes.parish_name.in_(parishes)
        )

    # Filter by location
    if locations:
        query = query.filter(
            Locations.location_name.in_(locations)
        )

    # Filter by unit
    if units:
        query = query.filter(
            Devices.unit_id.in_(units)
        )

    # Filter by division
    if divisions:
        query = query.filter(
            Divisions.division_name.in_(divisions)
        )

    # Filter by branch
    if branches:
        query = query.filter(
            Branches.branch_name.in_(branches)
        )

    # Filter by status
    if statuses:
        query = query.filter(
            SystemStatus.status_description.in_(statuses)
        )


    # Filter by deliver year
    if delivery_year is not None:
            query = query.filter(
                extract("year", Devices.delivery_date) == delivery_year
            )

    # Filter by deliver month
    if delivery_month is not None:
        query = query.filter(
            extract("month", Devices.delivery_date) == delivery_month
        )

    # Filter by deliver quarter
    if delivery_quarter is not None:
        query = query.filter(
            extract("quarter", Devices.delivery_date) == delivery_quarter
        )


    # Filter by deployment year
    if deployment_year is not None:
            query = query.filter(
                extract("year", Devices.deployment_date) == deployment_year
            )

    # Filter by deployment month
    if deployment_month is not None:
        query = query.filter(
            extract("month", Devices.deployment_date) == deployment_month
        )

    # Filter by deployment quarter
    if deployment_quarter is not None:
        query = query.filter(
            extract("quarter", Devices.deployment_date) == deployment_quarter
        )

    # Filter by deployment year
    if returned_year is not None:
            query = query.filter(
                extract("year", Devices.return_date) == returned_year
            )

    # Filter by deployment month
    if returned_month is not None:
        query = query.filter(
            extract("month", Devices.return_date) == returned_month
        )

    # Filter by deployment quarter
    if returned_quarter is not None:
        query = query.filter(
            extract("quarter", Devices.return_date) == returned_quarter
        )

    results = query.all()

    result_list = []

    for device, firstname, lastname, status_description, ltype_name, location_name, unit_name, parish_name, division_name, branch_name, workbench_name in results:

        client_name = None

        if firstname or lastname:
            client_name = f"{firstname or ''} {lastname or ''}".strip()

        item = {
            "devices_id": device.devices_id,
            "category": device.category,
            "brand": device.brand,
            "model": device.model,
            "serial_number": device.serial_number,
            "inventory_number": device.inventory_number,
            "delivery_date": device.delivery_date,
            "deployment_date": device.deployment_date,
            "deployed_by": device.deployed_by,
            "bos_date": device.bos_date,
            "bos_by": device.bos_by,
            "supplier_name": device.supplier_name,
            "device_cost": device.device_cost,
            "added_by": device.added_by,
            "last_updated_by": device.last_updated_by,
            "last_updated_date": device.last_updated_date,
            "repaired_date": device.repaired_date,
            "repaired_by": device.repaired_by,

            "return_date": device.return_date,
            "client_name": client_name,
            "status_description": status_description,
            "ltype_name": ltype_name,
            "location_name": location_name,
            "unit_id": device.unit_id,
            "unit_name": unit_name,
            "parish_name": parish_name,
            "division_name": division_name,
            "branch_name": branch_name,
            "workbench_name": workbench_name,
            "verification": device.verification,
            "verified_by": device.verified_by,
            "pending_delete": device.pending_delete,
            "pending_delete_by": device.pending_delete_by,
        }

        result_list.append(item)

        for item in result_list:
            print(item)

    return result_list

@app.get("/filter-delivery-date/")
def filter_delivery_date(
    year: Optional[int] = None,
    month: Optional[int] = None,
    quarter: Optional[int] = None,
    current_user: user_dependency = None,
    db: Session = Depends(get_db)
):
    query = (
        db.query(
            Devices.devices_id,
            Devices.category,
            Devices.brand,
            Devices.model,
            Devices.serial_number,
            Devices.inventory_number,
            Devices.delivery_date,
            Divisions.division_name,
            SystemStatus.status_description,
        )
        .join(Divisions, Devices.division_id == Divisions.division_id)
        .join(SystemStatus, Devices.status_id == SystemStatus.status_id)
    )

    if year is not None:
        query = query.filter(
            extract("year", Devices.delivery_date) == year
        )

    if month is not None:
        query = query.filter(
            extract("month", Devices.delivery_date) == month
        )

    if quarter is not None:
        query = query.filter(
            extract("quarter", Devices.delivery_date) == quarter
        )

    # Execute the query
    results = query.all()

    return [
        {
            "devices_id": r.devices_id,
            "category": r.category,
            "brand": r.brand,
            "model": r.model,
            "serial_number": r.serial_number,
            "inventory_number": r.inventory_number,
            "delivery_date": r.delivery_date,
            "status_description": r.status_description,
            "division_name": r.division_name,
        }
        for r in results
    ]


@app.get('/filter-being-repaired/')
def filter_being_repaired(current_user: user_dependency, db: Session=Depends(get_db)):
    query = (
        db.query(
            Devices.devices_id,
            Devices.category,
            Devices.brand,
            Devices.model,
            Devices.serial_number,
            Devices.inventory_number,
            Devices.delivery_date,
            Divisions.division_name,
            SystemStatus.status_description,
            Clients.firstname,
            Clients.lastname,
        )
        .outerjoin(Divisions, Devices.division_id == Divisions.division_id)
        .outerjoin(SystemStatus, Devices.status_id == SystemStatus.status_id)
        .outerjoin(Clients, Devices.client_id == Clients.client_id)
    )

    query = query.filter(Devices.status_id == 2)

    results = query.all()

    return [
        {
            "devices_id": r.devices_id,
            "category": r.category,
            "brand": r.brand,
            "model": r.model,
            "serial_number": r.serial_number,
            "inventory_number": r.inventory_number,
            "delivery_date": r.delivery_date,
            "status_description": r.status_description,
            "division_name": r.division_name,
            "client_first_name": r.firstname,
            "client_last_name": r.lastname,
        }
        for r in results
    ]

@app.post("/update-status/", status_code=status.HTTP_201_CREATED)
async def update_status(status_box: UpdateStatusRequest, current_user: user_dependency, db: Session=Depends(get_db)):
    existing_statuses = db.query(SystemStatus.status_id).all()
    existing_statuses = [row[0] for row in existing_statuses]
    device = db.query(Devices).filter(Devices.serial_number == status_box.serial_number).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    elif status_box.new_status not in existing_statuses:
        raise HTTPException(status_code=404, detail="Status not found")
    
    elif device.status_id == status_box.new_status:
        raise HTTPException(status_code=404, detail="Device already has this status")
    
    else:
        if device.status_id == 2 and status_box.new_status == 1:
            device.repaired_date = datetime.now().strftime("%Y-%m-%d")
            device.repaired_by = current_user.firstname + " " + current_user.lastname

        device.status_id = status_box.new_status

        db.commit()
        db.refresh(device)
        return device
    
@app.post("/update-device/")
async def update_device(new_device: UpdatePackage, current_user: user_dependency, db: Session=Depends(get_db)):
    device = db.query(Devices).filter(Devices.serial_number == new_device.serial_number).first()

    device2 = None
    bag = None
    adapter = None

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    update_data = new_device.dict(exclude_unset=True)

    print(update_data)

    if device.status_id == 6 and update_data.get("status_id") != 6:
        device.client_id = None

    for field, value in update_data.items():
        if hasattr(device, field):
            setattr(device, field, value)
    


    device2 = None

    if device.category == "Laptop":
        device2 = db.query(Laptops).filter(Laptops.devices_id == device.devices_id).first()

    elif device.category == "Desktop":
        device2 = db.query(Desktops).filter(Desktops.devices_id == device.devices_id).first()

    elif device.category == "Server":
        device2 = db.query(Servers).filter(Servers.devices_id == device.devices_id).first()

    elif device.category == "Tablet":
        device2 = db.query(Tablets).filter(Tablets.devices_id == device.devices_id).first()
        
        bag = db.query(Bags).filter(Bags.devices_id == device.devices_id).first()

        adapter = db.query(Adapters).filter(Adapters.devices_id == device.devices_id).first()

    elif device.category == "Mouse" or device.category == "Keyboard":
        device2 = db.query(MouseKeyboards).filter(MouseKeyboards.devices_id == device.devices_id).first()

    elif device.category == "Scanner":
        device2 = db.query(Scanners).filter(Scanners.devices_id == device.devices_id).first()

    elif device.category == "Surge Protector":
        device2 = db.query(SurgeProtectors).filter(SurgeProtectors.devices_id == device.devices_id).first()

    elif device.category == "UPS":
        device2 = db.query(UPS).filter(UPS.devices_id == device.devices_id).first()

    elif device.category == "Speaker":
        device2 = db.query(Speakers).filter(Speakers.devices_id == device.devices_id).first()

    elif device.category == "Other Equipment":
        device2 = db.query(OtherEquipments).filter(OtherEquipments.devices_id == device.devices_id).first()

    elif device.category == "Printer":
        device2 = db.query(Printers).filter(Printers.devices_id == device.devices_id).first()

    elif device.category == "CRAV":
        device2 = db.query(CRAVEquipments).filter(CRAVEquipments.devices_id == device.devices_id).first()

    elif device.category == "Network Switch":
        device2 = db.query(NetworkSwitches).filter(NetworkSwitches.devices_id == device.devices_id).first()

    elif device.category == "Monitor":
        device2 = db.query(Monitors).filter(Monitors.devices_id == device.devices_id).first()

    if device2:
        for field, value in update_data.items():
            if hasattr(device2, field):
                setattr(device2, field, value)

    if bag:
        for field, value in update_data.items():
            if hasattr(bag, field):
                setattr(bag, field, value)

    if adapter:
            for field, value in update_data.items():
                if hasattr(adapter, field):
                    setattr(adapter, field, value)

    

    # If the device status is changed to 5, record the current date and time
    if update_data.get("status_id") == 5:
        device.bos_date = datetime.now(timezone.utc)
        device.bos_by = current_user.firstname + " " + current_user.lastname

    if update_data.get("workbench_id") is not None:
        device.client_id = None


    device.last_updated_by = current_user.firstname + " " + current_user.lastname
    device.last_updated_date = datetime.now(timezone.utc)


    

    db.commit()
    db.refresh(device)
    if device2:
        db.refresh(device2)
        return device, device2
    
    else:
        return device

@app.delete('/remove-workbench-item/')
def remove_workbench_item_view(current_user: user_dependency, serial_number: str, workbench_id: int, db: Session=Depends(get_db)):
    device = db.query(Devices).filter(Devices.serial_number == serial_number).first()

    if not device:
        return {"message": "Device not found"}

    try:
        device.workbench_id = None

        db.commit()

        return {"message": "Device removed from workbench successfully"}

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@app.post('/verify-item/')
def verify_item_view(current_user: user_dependency, serial_number: str, db: Session=Depends(get_db)):
    verify = db.query(Devices).filter(Devices.serial_number == serial_number).first()

    if not verify:
        return {"message": "Device Not Found"}
    
    else:
        initial_user = verify.added_by
        verifying_user = current_user.firstname + " " + current_user.lastname

        if (initial_user != verifying_user) and (current_user.role_id >= 3):
            verify.verification = True
            verify.verified_by = verifying_user
            db.commit()

            return {"message": "Device has been Verified"}

        else:
            return {"message": "Cannot be verified by the same user"}

    
@app.post('/request-delete-item/')
def request_delete_item_view(current_user: user_dependency, serial_number: str, db: Session=Depends(get_db)):
    deleted = db.query(Devices).filter(Devices.serial_number == serial_number).first()

    if not deleted:
        raise HTTPException(status_code=404, detail="Device not found")
    
    else:
        deleted.pending_delete = True
        deleted.pending_delete_by = current_user.firstname + " " + current_user.lastname,
    
    db.commit()
    
    return {"message": "Device Delete has been requested"}

@app.post('/request-serial-change/')
def request_serial_change_view(current_user: user_dependency, current_serial_number: str, new_serial_number: str,  db: Session=Depends(get_db)):
    change_serial = db.query(Devices).filter(Devices.serial_number == current_serial_number).first()

    if not change_serial:
        return {"message": "Device Not Found"}

    if not new_serial_number or new_serial_number == "":
        return {"message": "Enter A New Serial number"}
    
    else:
        change_serial.pending_serial_change = new_serial_number
        change_serial.pending_serial_change_by = current_user.firstname + " " + current_user.lastname,
    
    db.commit()
    
    return {"message": "Device serial number change has been requested"}

@app.put('/remove-from-workbench/')
def remove_from_workbench(
    current_user: user_dependency,
    serial_number: str,
    workbench_id: int,
    db: Session = Depends(get_db)
):
    try:
        device = db.query(Devices).filter(
            Devices.serial_number == serial_number
        ).first()

        if device is None:
            raise HTTPException(
                status_code=404,
                detail={
                    "message": "Device Not Found"
                }
            )

        if device.workbench_id != workbench_id:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "Device does not belong to workbench"
                }
            )

        device.workbench_id = None

        device.last_updated_by = (
            current_user.firstname + " " + current_user.lastname
        )

        device.last_updated_date = datetime.now().strftime("%Y-%m-%d")

        db.commit()

        return {
            "message": "Device Removed Successfully"
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()

        print(f"Error Removing Device: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while removing the device"
            }
        )

@app.put('/add-to-workbench/')
def add_to_workbench(
    current_user: user_dependency,
    serial_number: str,
    workbench_id: int,
    db: Session = Depends(get_db)
):
    try:
        # Retrieve the device
        device = db.query(Devices).filter(
            Devices.serial_number == serial_number
        ).first()

        if device is None:
            raise HTTPException(
                status_code=404,
                detail={
                    "message": "Device Not Found"
                }
            )

        # Retrieve the workbench
        workbench = db.query(Workbenches).filter(
            Workbenches.workbench_id == workbench_id
        ).first()

        if workbench is None:
            raise HTTPException(
                status_code=404,
                detail={
                    "message": "Workbench Not Found"
                }
            )

        # Check if the device already belongs to this workbench
        if device.workbench_id == workbench_id:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "Device already belongs to this workbench"
                }
            )

        # Check if the device already belongs to this workbench
        if device.client_id:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "Device is assigned to a client"
                }
            )

        # Check if the device belongs to another workbench
        if device.workbench_id is not None:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "Device already belongs to another workbench"
                }
            )

        # Add device to the workbench
        device.workbench_id = workbench_id

        device.last_updated_by = (
            current_user.firstname + " " + current_user.lastname
        )

        device.last_updated_date = datetime.now().strftime("%Y-%m-%d")

        db.commit()

        return {
            "message": "Device Added to Workbench Successfully"
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()

        print(f"Error Adding Device to Workbench: {e}")

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected error occurred while adding the device"
            }
        )

@app.put('/update-client/')
def update_client_view(
    client_id: int,
    new_client: UpdateClientRequest,
    current_user: user_dependency,
    db: Session = Depends(get_db)
):
    client = (
        db.query(Clients)
        .filter(Clients.client_id == client_id)
        .first()
    )

    if client is None:
        raise HTTPException(
            status_code=404,
            detail={
                "message": "Client Not Found"
            }
        )

    update_data = new_client.model_dump(exclude_unset=True)

    # Check whether the new email belongs to another client
    if "email" in update_data:

        if update_data["email"] is not None:
            update_data["email"] = update_data["email"].strip()

        if not update_data["email"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Email Address Is Required"
                }
            )

        email_exists = (
            db.query(Clients)
            .filter(
                Clients.email == update_data["email"],
                Clients.client_id != client_id
            )
            .first()
        )

        if email_exists:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Email Address Already Exists"
                }
            )

    # Validate the selected unit and location
    selected_location_id = update_data.get(
        "location_id",
        client.location_id
    )

    selected_unit_id = update_data.get(
        "unit_id",
        client.unit_id
    )

    if selected_unit_id is not None:
        unit = (
            db.query(Units)
            .filter(
                Units.unit_id == selected_unit_id,
                Units.location_id == selected_location_id
            )
            .first()
        )

        if unit is None:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "The selected unit does not belong to the selected location"
                }
            )

    # Update the client's information
    for field, value in update_data.items():
        if hasattr(client, field):
            setattr(client, field, value)

    client.last_updated = datetime.now(timezone.utc).date()

    db.commit()
    db.refresh(client)

    return {
        "message": "Client Updated Successfully",
        "client": client
    }




from datetime import date

from sqlalchemy.orm import Session

from fastapi import HTTPException

from models import (
    Devices,
    Desktops,
    MouseKeyboards,
    Monitors,
    UPS,
    Comments
)

def create_base_device(
    db: Session,
    device_data,
    added_by: str,
    workbench_id: int | None = None
):

    new_device = Devices(

        category=device_data.category,

        brand=device_data.brand,
        model=device_data.model,

        serial_number=device_data.serial_number,
        inventory_number=device_data.inventory_number,

        delivery_date=device_data.delivery_date,
        deployment_date=device_data.deployment_date,
        bos_date=device_data.bos_date,
        return_date=device_data.return_date,

        supplier_name=device_data.supplier_name,
        device_cost=device_data.device_cost,

        status_id=device_data.status_id,

        parish_id=device_data.parish_id,
        ltype_id=device_data.ltype_id,
        location_id=device_data.location_id,
        unit_id=device_data.unit_id,
        division_id=device_data.division_id,
        branch_id=device_data.branch_id,

        workbench_id=workbench_id,

        added_by=added_by

    )

    db.add(new_device)

    db.flush()

    return new_device


def create_desktop_details(
    db: Session,
    device_data,
    devices_id: int
):

    desktop = Desktops(

        devices_id=devices_id,

        hard_disk_capacity_id=device_data.hard_disk_capacity_id,

        memory_capacity_id=device_data.memory_capacity_id,

        warranty_start_date=device_data.warranty_start_date,

        warranty_end_date=device_data.warranty_end_date,

        mac_address=device_data.mac_address,

        manufactured_date=device_data.manufactured_date,

        memory_type=device_data.memory_type,

        operating_system_id=device_data.operating_system_id,

        cpu_type_id=device_data.cpu_type_id,

        processor_speed=device_data.processor_speed,

        processor_type_id=device_data.processor_type_id,

        computer_name=device_data.computer_name,

        microsoft_office_version_id=device_data.microsoft_office_version_id,

        antivirus=device_data.antivirus,

        form_factor_id=device_data.form_factor_id,

        pdf_reader=device_data.pdf_reader

    )

    db.add(desktop)

    return desktop

def create_mouse_keyboard_details(
    db: Session,
    device_data,
    devices_id: int
):

    mouse_keyboard = MouseKeyboards(

        devices_id=devices_id,

        connection_type_id=device_data.connection_type_id

    )

    db.add(mouse_keyboard)

    return mouse_keyboard

def create_monitor_details(
    db: Session,
    device_data,
    devices_id: int
):

    monitor = Monitors(

        devices_id=devices_id,

        warranty_start_date=device_data.warranty_start_date,

        warranty_end_date=device_data.warranty_end_date,

        manufactured_date=device_data.manufactured_date,

        monitor_size=device_data.monitor_size,

        monitor_type_id=device_data.monitor_type_id

    )

    db.add(monitor)

    return monitor

def create_ups_details(
    db: Session,
    device_data,
    devices_id: int
):

    ups = UPS(

        devices_id=devices_id,

        number_of_outlets=device_data.number_of_outlets

    )

    db.add(ups)

    return ups

def create_device_comment(
    db: Session,
    device_data,
    devices_id: int,
    added_by: str
):

    if not device_data.comment:
        return

    comment_value = device_data.comment.strip()

    if not comment_value:
        return

    comment = Comments(
        devices_id=devices_id,
        comment_value=comment_value,
        added_by=added_by
    )

    db.add(comment)

    return comment


def create_device_record(
    db: Session,
    device_data,
    added_by: str,
    workbench_id: int | None = None
):

    category = device_data.category

    allowed_categories = {
        "Desktop",
        "Mouse",
        "Keyboard",
        "Monitor",
        "UPS"
    }

    if category not in allowed_categories:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported device category: {category}"
        )

    # Create general device record
    new_device = create_base_device(
        db=db,
        device_data=device_data,
        added_by=added_by,
        workbench_id=workbench_id
    )

    devices_id = new_device.devices_id

    # Create category-specific record
    if category == "Desktop":

        create_desktop_details(db, device_data, devices_id)

    elif category in ["Mouse", "Keyboard"]:

        create_mouse_keyboard_details(db, device_data, devices_id)

    elif category == "Monitor":

        create_monitor_details(db, device_data, devices_id)

    elif category == "UPS":

        create_ups_details(db, device_data, devices_id)

    # Create comment if provided
    create_device_comment(
        db=db,
        device_data=device_data,
        devices_id=devices_id,
        added_by=added_by
    )

    return new_device
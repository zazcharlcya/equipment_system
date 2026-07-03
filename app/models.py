from datetime import datetime
from app import db


class Department(db.Model):
    __tablename__ = "departments"

    department_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False, unique=True)
    location = db.Column(db.String(200))
    phone = db.Column(db.String(30))

    employees = db.relationship("Employee", back_populates="department")

    def __repr__(self):
        return f"<Department {self.name}>"


class Employee(db.Model):
    __tablename__ = "employees"

    employee_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    position = db.Column(db.String(100))
    department_id = db.Column(db.Integer, db.ForeignKey("departments.department_id"), nullable=False)
    phone = db.Column(db.String(30))
    email = db.Column(db.String(120))
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    department = db.relationship("Department", back_populates="employees")
    equipment_items = db.relationship("Equipment", back_populates="employee")

    def __repr__(self):
        return f"<Employee {self.full_name}>"


class EquipmentCategory(db.Model):
    __tablename__ = "equipment_categories"

    category_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(255))

    equipment_items = db.relationship("Equipment", back_populates="category")


class EquipmentStatus(db.Model):
    __tablename__ = "equipment_statuses"

    status_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)

    equipment_items = db.relationship("Equipment", back_populates="status")


class Supplier(db.Model):
    __tablename__ = "suppliers"

    supplier_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    contact_phone = db.Column(db.String(30))
    contact_email = db.Column(db.String(120))

    equipment_items = db.relationship("Equipment", back_populates="supplier")


class ActionType(db.Model):
    __tablename__ = "action_types"

    action_type_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)

    history_records = db.relationship("EquipmentHistory", back_populates="action_type")


class Equipment(db.Model):
    __tablename__ = "equipment"

    equipment_id = db.Column(db.Integer, primary_key=True)
    inventory_number = db.Column(db.String(30), nullable=False, unique=True)
    category_id = db.Column(db.Integer, db.ForeignKey("equipment_categories.category_id"), nullable=False)
    model = db.Column(db.String(150), nullable=False)
    serial_number = db.Column(db.String(100), unique=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey("suppliers.supplier_id"))
    purchase_date = db.Column(db.Date)
    purchase_price = db.Column(db.Numeric(12, 2))
    status_id = db.Column(db.Integer, db.ForeignKey("equipment_statuses.status_id"), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.department_id"))
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.employee_id"))
    warranty_until = db.Column(db.Date)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    category = db.relationship("EquipmentCategory", back_populates="equipment_items")
    status = db.relationship("EquipmentStatus", back_populates="equipment_items")
    supplier = db.relationship("Supplier", back_populates="equipment_items")
    department = db.relationship("Department")
    employee = db.relationship("Employee", back_populates="equipment_items")
    history = db.relationship("EquipmentHistory", back_populates="equipment", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Equipment {self.inventory_number} {self.model}>"


class EquipmentHistory(db.Model):
    __tablename__ = "equipment_history"

    history_id = db.Column(db.Integer, primary_key=True)
    equipment_id = db.Column(db.Integer, db.ForeignKey("equipment.equipment_id"), nullable=False)
    action_type_id = db.Column(db.Integer, db.ForeignKey("action_types.action_type_id"), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.employee_id"))
    department_id = db.Column(db.Integer, db.ForeignKey("departments.department_id"))
    action_date = db.Column(db.DateTime, default=datetime.utcnow)
    comment = db.Column(db.Text)

    equipment = db.relationship("Equipment", back_populates="history")
    action_type = db.relationship("ActionType", back_populates="history_records")
    employee = db.relationship("Employee")
    department = db.relationship("Department")

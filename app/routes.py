from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from sqlalchemy import func, or_

from app import db
from app.models import (
    Department, Employee, EquipmentCategory, EquipmentStatus,
    Supplier, ActionType, Equipment, EquipmentHistory
)

main_bp = Blueprint("main", __name__)


# =====================================================================
#  Главная страница / статистика
# =====================================================================
@main_bp.route("/")
def dashboard():
    total_equipment = Equipment.query.count()
    total_cost = db.session.query(func.coalesce(func.sum(Equipment.purchase_price), 0)).scalar()

    by_category = (
        db.session.query(EquipmentCategory.name, func.count(Equipment.equipment_id))
        .join(Equipment, Equipment.category_id == EquipmentCategory.category_id)
        .group_by(EquipmentCategory.name)
        .all()
    )
    by_status = (
        db.session.query(EquipmentStatus.name, func.count(Equipment.equipment_id))
        .join(Equipment, Equipment.status_id == EquipmentStatus.status_id)
        .group_by(EquipmentStatus.name)
        .all()
    )
    by_department = (
        db.session.query(Department.name, func.count(Equipment.equipment_id))
        .join(Equipment, Equipment.department_id == Department.department_id)
        .group_by(Department.name)
        .all()
    )

    recent_history = (
        EquipmentHistory.query.order_by(EquipmentHistory.action_date.desc()).limit(10).all()
    )

    return render_template(
        "dashboard.html",
        total_equipment=total_equipment,
        total_cost=total_cost,
        by_category=by_category,
        by_status=by_status,
        by_department=by_department,
        recent_history=recent_history,
    )


# =====================================================================
#  Техника: список + поиск/фильтрация
# =====================================================================
@main_bp.route("/equipment")
def equipment_list():
    query = Equipment.query

    q = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", type=int)
    status_id = request.args.get("status_id", type=int)
    department_id = request.args.get("department_id", type=int)

    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                Equipment.inventory_number.ilike(like),
                Equipment.model.ilike(like),
                Equipment.serial_number.ilike(like),
            )
        )
    if category_id:
        query = query.filter(Equipment.category_id == category_id)
    if status_id:
        query = query.filter(Equipment.status_id == status_id)
    if department_id:
        query = query.filter(Equipment.department_id == department_id)

    items = query.order_by(Equipment.equipment_id).all()

    return render_template(
        "equipment_list.html",
        items=items,
        categories=EquipmentCategory.query.order_by(EquipmentCategory.name).all(),
        statuses=EquipmentStatus.query.order_by(EquipmentStatus.name).all(),
        departments=Department.query.order_by(Department.name).all(),
        filters=request.args,
    )


def _equipment_form_context(item=None):
    return dict(
        item=item,
        categories=EquipmentCategory.query.order_by(EquipmentCategory.name).all(),
        statuses=EquipmentStatus.query.order_by(EquipmentStatus.name).all(),
        departments=Department.query.order_by(Department.name).all(),
        employees=Employee.query.order_by(Employee.full_name).all(),
        suppliers=Supplier.query.order_by(Supplier.name).all(),
    )


@main_bp.route("/equipment/add", methods=["GET", "POST"])
def equipment_add():
    if request.method == "POST":
        try:
            item = Equipment(
                inventory_number=request.form["inventory_number"].strip(),
                category_id=request.form["category_id"],
                model=request.form["model"].strip(),
                serial_number=request.form.get("serial_number") or None,
                supplier_id=request.form.get("supplier_id") or None,
                purchase_date=request.form.get("purchase_date") or None,
                purchase_price=request.form.get("purchase_price") or None,
                status_id=request.form["status_id"],
                department_id=request.form.get("department_id") or None,
                employee_id=request.form.get("employee_id") or None,
                warranty_until=request.form.get("warranty_until") or None,
                notes=request.form.get("notes") or None,
            )
            db.session.add(item)
            db.session.flush()

            receipt_action = ActionType.query.filter_by(name="Поступление").first()
            db.session.add(EquipmentHistory(
                equipment_id=item.equipment_id,
                action_type_id=receipt_action.action_type_id,
                employee_id=item.employee_id,
                department_id=item.department_id,
                comment="Оприходование новой единицы техники",
            ))
            db.session.commit()
            flash(f"Техника «{item.inventory_number}» добавлена.", "success")
            return redirect(url_for("main.equipment_list"))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка добавления: {e}", "danger")

    return render_template("equipment_form.html", **_equipment_form_context())


@main_bp.route("/equipment/<int:equipment_id>/edit", methods=["GET", "POST"])
def equipment_edit(equipment_id):
    item = Equipment.query.get_or_404(equipment_id)

    if request.method == "POST":
        try:
            item.inventory_number = request.form["inventory_number"].strip()
            item.category_id = request.form["category_id"]
            item.model = request.form["model"].strip()
            item.serial_number = request.form.get("serial_number") or None
            item.supplier_id = request.form.get("supplier_id") or None
            item.purchase_date = request.form.get("purchase_date") or None
            item.purchase_price = request.form.get("purchase_price") or None
            item.status_id = request.form["status_id"]
            item.department_id = request.form.get("department_id") or None
            item.employee_id = request.form.get("employee_id") or None
            item.warranty_until = request.form.get("warranty_until") or None
            item.notes = request.form.get("notes") or None

            db.session.commit()  # триггер БД сам залогирует изменение статуса/сотрудника/подразделения
            flash(f"Техника «{item.inventory_number}» обновлена.", "success")
            return redirect(url_for("main.equipment_list"))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка обновления: {e}", "danger")

    return render_template("equipment_form.html", **_equipment_form_context(item))


@main_bp.route("/equipment/<int:equipment_id>/delete", methods=["POST"])
def equipment_delete(equipment_id):
    item = Equipment.query.get_or_404(equipment_id)
    inv = item.inventory_number
    db.session.delete(item)
    db.session.commit()
    flash(f"Техника «{inv}» удалена.", "success")
    return redirect(url_for("main.equipment_list"))


@main_bp.route("/equipment/<int:equipment_id>")
def equipment_detail(equipment_id):
    item = Equipment.query.get_or_404(equipment_id)
    history = (
        EquipmentHistory.query
        .filter_by(equipment_id=equipment_id)
        .order_by(EquipmentHistory.action_date.desc())
        .all()
    )
    return render_template("equipment_detail.html", item=item, history=history)


# =====================================================================
#  Сотрудники: CRUD
# =====================================================================
@main_bp.route("/employees")
def employee_list():
    items = Employee.query.order_by(Employee.full_name).all()
    return render_template("employees_list.html", items=items)


@main_bp.route("/employees/add", methods=["GET", "POST"])
def employee_add():
    if request.method == "POST":
        try:
            emp = Employee(
                full_name=request.form["full_name"].strip(),
                position=request.form.get("position") or None,
                department_id=request.form["department_id"],
                phone=request.form.get("phone") or None,
                email=request.form.get("email") or None,
                is_active=bool(request.form.get("is_active")),
            )
            db.session.add(emp)
            db.session.commit()
            flash(f"Сотрудник «{emp.full_name}» добавлен.", "success")
            return redirect(url_for("main.employee_list"))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка: {e}", "danger")

    return render_template("employee_form.html", item=None,
                            departments=Department.query.order_by(Department.name).all())


@main_bp.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
def employee_edit(employee_id):
    emp = Employee.query.get_or_404(employee_id)
    if request.method == "POST":
        try:
            emp.full_name = request.form["full_name"].strip()
            emp.position = request.form.get("position") or None
            emp.department_id = request.form["department_id"]
            emp.phone = request.form.get("phone") or None
            emp.email = request.form.get("email") or None
            emp.is_active = bool(request.form.get("is_active"))
            db.session.commit()
            flash(f"Сотрудник «{emp.full_name}» обновлён.", "success")
            return redirect(url_for("main.employee_list"))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка: {e}", "danger")

    return render_template("employee_form.html", item=emp,
                            departments=Department.query.order_by(Department.name).all())


@main_bp.route("/employees/<int:employee_id>/delete", methods=["POST"])
def employee_delete(employee_id):
    emp = Employee.query.get_or_404(employee_id)
    if emp.equipment_items:
        flash("Нельзя удалить сотрудника: за ним закреплена техника.", "danger")
        return redirect(url_for("main.employee_list"))
    name = emp.full_name
    db.session.delete(emp)
    db.session.commit()
    flash(f"Сотрудник «{name}» удалён.", "success")
    return redirect(url_for("main.employee_list"))


# =====================================================================
#  Подразделения: CRUD
# =====================================================================
@main_bp.route("/departments")
def department_list():
    items = Department.query.order_by(Department.name).all()
    return render_template("departments_list.html", items=items)


@main_bp.route("/departments/add", methods=["GET", "POST"])
def department_add():
    if request.method == "POST":
        try:
            dep = Department(
                name=request.form["name"].strip(),
                location=request.form.get("location") or None,
                phone=request.form.get("phone") or None,
            )
            db.session.add(dep)
            db.session.commit()
            flash(f"Подразделение «{dep.name}» добавлено.", "success")
            return redirect(url_for("main.department_list"))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка: {e}", "danger")
    return render_template("department_form.html", item=None)


@main_bp.route("/departments/<int:department_id>/edit", methods=["GET", "POST"])
def department_edit(department_id):
    dep = Department.query.get_or_404(department_id)
    if request.method == "POST":
        try:
            dep.name = request.form["name"].strip()
            dep.location = request.form.get("location") or None
            dep.phone = request.form.get("phone") or None
            db.session.commit()
            flash(f"Подразделение «{dep.name}» обновлено.", "success")
            return redirect(url_for("main.department_list"))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка: {e}", "danger")
    return render_template("department_form.html", item=dep)


@main_bp.route("/departments/<int:department_id>/delete", methods=["POST"])
def department_delete(department_id):
    dep = Department.query.get_or_404(department_id)
    if dep.employees:
        flash("Нельзя удалить подразделение: в нём числятся сотрудники.", "danger")
        return redirect(url_for("main.department_list"))
    name = dep.name
    db.session.delete(dep)
    db.session.commit()
    flash(f"Подразделение «{name}» удалено.", "success")
    return redirect(url_for("main.department_list"))


# =====================================================================
#  Справочники (категории, статусы, поставщики) — упрощённый CRUD
# =====================================================================
@main_bp.route("/references")
def references():
    return render_template(
        "references.html",
        categories=EquipmentCategory.query.order_by(EquipmentCategory.name).all(),
        statuses=EquipmentStatus.query.order_by(EquipmentStatus.name).all(),
        suppliers=Supplier.query.order_by(Supplier.name).all(),
    )


@main_bp.route("/references/category/add", methods=["POST"])
def category_add():
    name = request.form.get("name", "").strip()
    if name:
        db.session.add(EquipmentCategory(name=name, description=request.form.get("description") or None))
        db.session.commit()
        flash("Категория добавлена.", "success")
    return redirect(url_for("main.references"))


@main_bp.route("/references/category/<int:category_id>/delete", methods=["POST"])
def category_delete(category_id):
    cat = EquipmentCategory.query.get_or_404(category_id)
    if cat.equipment_items:
        flash("Нельзя удалить категорию: есть техника этой категории.", "danger")
    else:
        db.session.delete(cat)
        db.session.commit()
        flash("Категория удалена.", "success")
    return redirect(url_for("main.references"))


@main_bp.route("/references/supplier/add", methods=["POST"])
def supplier_add():
    name = request.form.get("name", "").strip()
    if name:
        db.session.add(Supplier(
            name=name,
            contact_phone=request.form.get("contact_phone") or None,
            contact_email=request.form.get("contact_email") or None,
        ))
        db.session.commit()
        flash("Поставщик добавлен.", "success")
    return redirect(url_for("main.references"))


@main_bp.route("/references/supplier/<int:supplier_id>/delete", methods=["POST"])
def supplier_delete(supplier_id):
    sup = Supplier.query.get_or_404(supplier_id)
    if sup.equipment_items:
        flash("Нельзя удалить поставщика: есть техника от этого поставщика.", "danger")
    else:
        db.session.delete(sup)
        db.session.commit()
        flash("Поставщик удалён.", "success")
    return redirect(url_for("main.references"))


# =====================================================================
#  JSON-эндпоинты для графиков на дашборде (Chart.js)
# =====================================================================
@main_bp.route("/api/stats/by-category")
def api_stats_by_category():
    data = (
        db.session.query(EquipmentCategory.name, func.count(Equipment.equipment_id))
        .join(Equipment, Equipment.category_id == EquipmentCategory.category_id)
        .group_by(EquipmentCategory.name)
        .all()
    )
    return jsonify({"labels": [d[0] for d in data], "values": [d[1] for d in data]})


@main_bp.route("/api/stats/by-status")
def api_stats_by_status():
    data = (
        db.session.query(EquipmentStatus.name, func.count(Equipment.equipment_id))
        .join(Equipment, Equipment.status_id == EquipmentStatus.status_id)
        .group_by(EquipmentStatus.name)
        .all()
    )
    return jsonify({"labels": [d[0] for d in data], "values": [d[1] for d in data]})

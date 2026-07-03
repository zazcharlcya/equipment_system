-- =====================================================================
-- Информационная система учёта компьютерной техники организации
-- СУБД: PostgreSQL 14+
-- Схема базы данных (DDL)
-- =====================================================================

DROP TABLE IF EXISTS equipment_history CASCADE;
DROP TABLE IF EXISTS equipment CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS departments CASCADE;
DROP TABLE IF EXISTS equipment_categories CASCADE;
DROP TABLE IF EXISTS equipment_statuses CASCADE;
DROP TABLE IF EXISTS suppliers CASCADE;
DROP TABLE IF EXISTS action_types CASCADE;

-- ---------------------------------------------------------------------
-- Справочник: подразделения организации
-- ---------------------------------------------------------------------
CREATE TABLE departments (
    department_id   SERIAL PRIMARY KEY,
    name            VARCHAR(150) NOT NULL UNIQUE,
    location        VARCHAR(200),
    phone           VARCHAR(30)
);

-- ---------------------------------------------------------------------
-- Справочник: сотрудники
-- ---------------------------------------------------------------------
CREATE TABLE employees (
    employee_id     SERIAL PRIMARY KEY,
    full_name       VARCHAR(150) NOT NULL,
    position        VARCHAR(100),
    department_id   INTEGER NOT NULL REFERENCES departments(department_id)
                        ON UPDATE CASCADE ON DELETE RESTRICT,
    phone           VARCHAR(30),
    email           VARCHAR(120),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE
);

-- ---------------------------------------------------------------------
-- Справочник: категории техники (ПК, монитор, принтер, ноутбук...)
-- ---------------------------------------------------------------------
CREATE TABLE equipment_categories (
    category_id     SERIAL PRIMARY KEY,
    name            VARCHAR(100) NOT NULL UNIQUE,
    description     VARCHAR(255)
);

-- ---------------------------------------------------------------------
-- Справочник: статусы техники
-- ---------------------------------------------------------------------
CREATE TABLE equipment_statuses (
    status_id       SERIAL PRIMARY KEY,
    name            VARCHAR(50) NOT NULL UNIQUE      -- в эксплуатации, на складе, в ремонте, списано
);

-- ---------------------------------------------------------------------
-- Справочник: поставщики
-- ---------------------------------------------------------------------
CREATE TABLE suppliers (
    supplier_id     SERIAL PRIMARY KEY,
    name            VARCHAR(150) NOT NULL,
    contact_phone   VARCHAR(30),
    contact_email   VARCHAR(120)
);

-- ---------------------------------------------------------------------
-- Справочник: типы действий для истории движения техники
-- ---------------------------------------------------------------------
CREATE TABLE action_types (
    action_type_id  SERIAL PRIMARY KEY,
    name            VARCHAR(50) NOT NULL UNIQUE      -- выдача, возврат, перемещение, ремонт, списание, поступление
);

-- ---------------------------------------------------------------------
-- Основная таблица: техника
-- ---------------------------------------------------------------------
CREATE TABLE equipment (
    equipment_id        SERIAL PRIMARY KEY,
    inventory_number    VARCHAR(30) NOT NULL UNIQUE,
    category_id         INTEGER NOT NULL REFERENCES equipment_categories(category_id)
                            ON UPDATE CASCADE ON DELETE RESTRICT,
    model               VARCHAR(150) NOT NULL,
    serial_number       VARCHAR(100) UNIQUE,
    supplier_id         INTEGER REFERENCES suppliers(supplier_id)
                            ON UPDATE CASCADE ON DELETE SET NULL,
    purchase_date       DATE,
    purchase_price      NUMERIC(12,2) CHECK (purchase_price >= 0),
    status_id           INTEGER NOT NULL REFERENCES equipment_statuses(status_id)
                            ON UPDATE CASCADE ON DELETE RESTRICT,
    department_id       INTEGER REFERENCES departments(department_id)
                            ON UPDATE CASCADE ON DELETE SET NULL,
    employee_id         INTEGER REFERENCES employees(employee_id)
                            ON UPDATE CASCADE ON DELETE SET NULL,
    warranty_until      DATE,
    notes               TEXT,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_equipment_category   ON equipment(category_id);
CREATE INDEX idx_equipment_status     ON equipment(status_id);
CREATE INDEX idx_equipment_department ON equipment(department_id);
CREATE INDEX idx_equipment_employee   ON equipment(employee_id);

-- ---------------------------------------------------------------------
-- История использования / движения техники
-- ---------------------------------------------------------------------
CREATE TABLE equipment_history (
    history_id      SERIAL PRIMARY KEY,
    equipment_id    INTEGER NOT NULL REFERENCES equipment(equipment_id)
                        ON UPDATE CASCADE ON DELETE CASCADE,
    action_type_id  INTEGER NOT NULL REFERENCES action_types(action_type_id)
                        ON UPDATE CASCADE ON DELETE RESTRICT,
    employee_id     INTEGER REFERENCES employees(employee_id)
                        ON UPDATE CASCADE ON DELETE SET NULL,
    department_id   INTEGER REFERENCES departments(department_id)
                        ON UPDATE CASCADE ON DELETE SET NULL,
    action_date     TIMESTAMP NOT NULL DEFAULT NOW(),
    comment         TEXT
);

CREATE INDEX idx_history_equipment ON equipment_history(equipment_id);
CREATE INDEX idx_history_date      ON equipment_history(action_date);

-- =====================================================================
-- Триггер: при изменении статуса/сотрудника/подразделения техники
-- автоматически пишем запись в историю (обеспечение целостности учёта)
-- =====================================================================
CREATE OR REPLACE FUNCTION fn_log_equipment_change() RETURNS TRIGGER AS $$
DECLARE
    v_action_name VARCHAR(50);
    v_action_id   INTEGER;
BEGIN
    IF (OLD.status_id IS DISTINCT FROM NEW.status_id) THEN
        SELECT name INTO v_action_name FROM equipment_statuses WHERE status_id = NEW.status_id;
        SELECT action_type_id INTO v_action_id FROM action_types WHERE name = 'Смена статуса';
    ELSIF (OLD.employee_id IS DISTINCT FROM NEW.employee_id) THEN
        IF NEW.employee_id IS NOT NULL THEN
            SELECT action_type_id INTO v_action_id FROM action_types WHERE name = 'Выдача';
        ELSE
            SELECT action_type_id INTO v_action_id FROM action_types WHERE name = 'Возврат';
        END IF;
    ELSIF (OLD.department_id IS DISTINCT FROM NEW.department_id) THEN
        SELECT action_type_id INTO v_action_id FROM action_types WHERE name = 'Перемещение';
    ELSE
        RETURN NEW;
    END IF;

    INSERT INTO equipment_history (equipment_id, action_type_id, employee_id, department_id, comment)
    VALUES (NEW.equipment_id, v_action_id, NEW.employee_id, NEW.department_id, 'Автоматическая запись при обновлении записи техники');

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_equipment_change
AFTER UPDATE ON equipment
FOR EACH ROW
EXECUTE FUNCTION fn_log_equipment_change();

-- =====================================================================
-- Представление: сводная информация по технике (для удобных выборок)
-- =====================================================================
CREATE OR REPLACE VIEW v_equipment_full AS
SELECT
    e.equipment_id,
    e.inventory_number,
    c.name          AS category,
    e.model,
    e.serial_number,
    s.name          AS status,
    d.name          AS department,
    emp.full_name   AS employee,
    e.purchase_date,
    e.purchase_price,
    e.warranty_until,
    sup.name        AS supplier
FROM equipment e
JOIN equipment_categories c ON c.category_id = e.category_id
JOIN equipment_statuses  s ON s.status_id  = e.status_id
LEFT JOIN departments    d ON d.department_id = e.department_id
LEFT JOIN employees      emp ON emp.employee_id = e.employee_id
LEFT JOIN suppliers      sup ON sup.supplier_id = e.supplier_id;

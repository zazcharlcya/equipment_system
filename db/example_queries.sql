-- =====================================================================
-- Примеры аналитических SQL-запросов
-- (демонстрация выполнения выборок и статистики поверх схемы БД)
-- =====================================================================

-- 1. Полная информация по всей технике (через представление)
SELECT * FROM v_equipment_full ORDER BY inventory_number;

-- 2. Количество единиц техники по категориям
SELECT c.name AS category, COUNT(*) AS total
FROM equipment e
JOIN equipment_categories c ON c.category_id = e.category_id
GROUP BY c.name
ORDER BY total DESC;

-- 3. Количество и суммарная стоимость техники по подразделениям
SELECT d.name AS department,
       COUNT(e.equipment_id) AS equipment_count,
       COALESCE(SUM(e.purchase_price), 0) AS total_cost
FROM departments d
LEFT JOIN equipment e ON e.department_id = d.department_id
GROUP BY d.name
ORDER BY total_cost DESC;

-- 4. Техника, требующая внимания: истекает гарантия в течение 60 дней
SELECT inventory_number, model, warranty_until
FROM equipment
WHERE warranty_until IS NOT NULL
  AND warranty_until BETWEEN CURRENT_DATE AND CURRENT_DATE + INTERVAL '60 days'
ORDER BY warranty_until;

-- 5. Сотрудники с наибольшим количеством закреплённой техники
SELECT emp.full_name, d.name AS department, COUNT(e.equipment_id) AS items_count
FROM employees emp
JOIN departments d ON d.department_id = emp.department_id
LEFT JOIN equipment e ON e.employee_id = emp.employee_id
GROUP BY emp.full_name, d.name
ORDER BY items_count DESC;

-- 6. Техника в ремонте или списанная (проблемные статусы)
SELECT inventory_number, model, s.name AS status, notes
FROM equipment e
JOIN equipment_statuses s ON s.status_id = e.status_id
WHERE s.name IN ('В ремонте', 'Списано');

-- 7. Полная история движения конкретной единицы техники (пример: INV-000001)
SELECT h.action_date, at.name AS action, emp.full_name AS employee, d.name AS department, h.comment
FROM equipment_history h
JOIN action_types at ON at.action_type_id = h.action_type_id
LEFT JOIN employees emp ON emp.employee_id = h.employee_id
LEFT JOIN departments d ON d.department_id = h.department_id
JOIN equipment e ON e.equipment_id = h.equipment_id
WHERE e.inventory_number = 'INV-000001'
ORDER BY h.action_date;

-- 8. Средняя стоимость техники по категориям
SELECT c.name AS category, ROUND(AVG(e.purchase_price), 2) AS avg_price
FROM equipment e
JOIN equipment_categories c ON c.category_id = e.category_id
WHERE e.purchase_price IS NOT NULL
GROUP BY c.name
ORDER BY avg_price DESC;

-- 9. Поставщики и суммарный объём закупок у каждого
SELECT sup.name AS supplier, COUNT(e.equipment_id) AS items_supplied,
       COALESCE(SUM(e.purchase_price), 0) AS total_spent
FROM suppliers sup
LEFT JOIN equipment e ON e.supplier_id = sup.supplier_id
GROUP BY sup.name
ORDER BY total_spent DESC;

-- 10. Техника без закреплённого сотрудника (на складе / свободная)
SELECT inventory_number, model, s.name AS status, d.name AS department
FROM equipment e
JOIN equipment_statuses s ON s.status_id = e.status_id
LEFT JOIN departments d ON d.department_id = e.department_id
WHERE e.employee_id IS NULL;

<div align="center">

# 🖥️ Учёт компьютерной техники

### Информационная система для автоматизации учёта IT-оборудования организации

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00?style=for-the-badge&logo=python&logoColor=white)](https://www.sqlalchemy.org/)
[![License](https://img.shields.io/badge/license-MIT-brightgreen?style=for-the-badge)](#)

[![Telegram](https://img.shields.io/badge/Telegram-@skreamdead-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/skreamdead)

**🇷🇺 [Русский](#-русский) · 🇬🇧 [English](#-english)**

</div>

---

## 🇷🇺 Русский

### 📌 О проекте

Учебный проект (производственная практика, ПМ.02) — информационная система для автоматизации учёта компьютерной техники организации: оборудование, сотрудники, подразделения, полная история использования и движения техники.

### ⚙️ Стек технологий

| Слой | Технология |
|---|---|
| Backend | Python 3.11+, Flask |
| ORM | SQLAlchemy |
| База данных | PostgreSQL 14+ |
| Frontend | Jinja2, Chart.js, чистый CSS |
| Целостность данных | FK, CHECK, UNIQUE, триггеры БД |

### ✨ Возможности

- 📊 **Дашборд** — статистика в реальном времени, графики по категориям и статусам техники, лента последних событий
- 🖥️ **Учёт техники** — CRUD, поиск по инв. номеру/модели/серийнику, фильтры, карточка с полной историей
- 👥 **Сотрудники и подразделения** — CRUD с защитой от удаления при наличии связанных данных
- 📚 **Справочники** — категории техники, поставщики
- 🔁 **Автоматическая история** — триггер БД сам логирует смену статуса, выдачу/возврат и перемещение техники

### 🗂️ ER-диаграмма базы данных

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : "содержит"
    DEPARTMENTS ||--o{ EQUIPMENT : "закреплена техника"
    EMPLOYEES ||--o{ EQUIPMENT : "закреплена техника"
    EQUIPMENT_CATEGORIES ||--o{ EQUIPMENT : "категория"
    EQUIPMENT_STATUSES ||--o{ EQUIPMENT : "статус"
    SUPPLIERS ||--o{ EQUIPMENT : "поставщик"
    EQUIPMENT ||--o{ EQUIPMENT_HISTORY : "история"
    EMPLOYEES ||--o{ EQUIPMENT_HISTORY : "участник события"
    DEPARTMENTS ||--o{ EQUIPMENT_HISTORY : "подразделение события"
    ACTION_TYPES ||--o{ EQUIPMENT_HISTORY : "тип действия"

    DEPARTMENTS {
        int department_id PK
        string name
        string location
        string phone
    }
    EMPLOYEES {
        int employee_id PK
        string full_name
        string position
        int department_id FK
        string phone
        string email
        bool is_active
    }
    EQUIPMENT_CATEGORIES {
        int category_id PK
        string name
        string description
    }
    EQUIPMENT_STATUSES {
        int status_id PK
        string name
    }
    SUPPLIERS {
        int supplier_id PK
        string name
        string contact_phone
        string contact_email
    }
    EQUIPMENT {
        int equipment_id PK
        string inventory_number
        int category_id FK
        string model
        string serial_number
        int supplier_id FK
        date purchase_date
        numeric purchase_price
        int status_id FK
        int department_id FK
        int employee_id FK
        date warranty_until
        text notes
    }
    ACTION_TYPES {
        int action_type_id PK
        string name
    }
    EQUIPMENT_HISTORY {
        int history_id PK
        int equipment_id FK
        int action_type_id FK
        int employee_id FK
        int department_id FK
        timestamp action_date
        text comment
    }
```

### 🚀 Быстрый старт

**1. База данных**

```bash
cd db
chmod +x init_db.sh
./init_db.sh postgres equipment_db
```

**2. Python-окружение**

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**3. Настройка подключения**

```bash
cp .env.example .env
# отредактируйте DATABASE_URL под свои данные PostgreSQL
```

**4. Запуск**

```bash
python run.py
```

Приложение доступно на **http://localhost:5000** 🎉

### 🗃️ Структура проекта

```
equipment_system/
├── app/
│   ├── __init__.py        # фабрика приложения Flask
│   ├── models.py          # SQLAlchemy-модели
│   ├── routes.py          # маршруты: CRUD, поиск, статистика
│   ├── templates/         # HTML-шаблоны
│   └── static/css/        # стили
├── db/
│   ├── schema.sql         # DDL: таблицы, связи, триггеры, представление
│   ├── seed.sql           # тестовые данные
│   ├── example_queries.sql# примеры аналитических запросов
│   └── init_db.sh         # скрипт создания и наполнения БД
├── run.py
├── requirements.txt
└── .env.example
```

### 🔒 Целостность данных

- Первичные и внешние ключи с явными правилами `ON UPDATE` / `ON DELETE`
- `UNIQUE` на инвентарном номере, серийном номере, названиях справочников
- `CHECK` (например, `purchase_price >= 0`)
- Триггер `trg_equipment_change` — автоматическое логирование изменений в историю
- Представление `v_equipment_full` — единая точка для отчётных выборок

### 💬 Автор на связи

Вопросы, баги, предложения — пиши в Telegram: **[@skreamdead](https://t.me/skreamdead)**

---

## 🇬🇧 English

### 📌 About

An academic project (production practice) — an information system for automating computer equipment accounting within an organization: hardware, employees, departments, and full usage/movement history.

### ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, Flask |
| ORM | SQLAlchemy |
| Database | PostgreSQL 14+ |
| Frontend | Jinja2, Chart.js, plain CSS |
| Data integrity | FK, CHECK, UNIQUE, DB triggers |

### ✨ Features

- 📊 **Dashboard** — live stats, category/status charts, recent activity feed
- 🖥️ **Equipment registry** — CRUD, search by inventory/model/serial number, filters, full history per item
- 👥 **Employees & departments** — CRUD with delete protection when related records exist
- 📚 **Reference data** — equipment categories, suppliers
- 🔁 **Automatic history logging** — a DB trigger logs status changes, issue/return, and transfers automatically

### 🗂️ Database ER Diagram

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : "has"
    DEPARTMENTS ||--o{ EQUIPMENT : "assigned to"
    EMPLOYEES ||--o{ EQUIPMENT : "assigned to"
    EQUIPMENT_CATEGORIES ||--o{ EQUIPMENT : "category"
    EQUIPMENT_STATUSES ||--o{ EQUIPMENT : "status"
    SUPPLIERS ||--o{ EQUIPMENT : "supplier"
    EQUIPMENT ||--o{ EQUIPMENT_HISTORY : "history"
    EMPLOYEES ||--o{ EQUIPMENT_HISTORY : "event actor"
    DEPARTMENTS ||--o{ EQUIPMENT_HISTORY : "event department"
    ACTION_TYPES ||--o{ EQUIPMENT_HISTORY : "action type"

    DEPARTMENTS {
        int department_id PK
        string name
        string location
        string phone
    }
    EMPLOYEES {
        int employee_id PK
        string full_name
        string position
        int department_id FK
        string phone
        string email
        bool is_active
    }
    EQUIPMENT_CATEGORIES {
        int category_id PK
        string name
        string description
    }
    EQUIPMENT_STATUSES {
        int status_id PK
        string name
    }
    SUPPLIERS {
        int supplier_id PK
        string name
        string contact_phone
        string contact_email
    }
    EQUIPMENT {
        int equipment_id PK
        string inventory_number
        int category_id FK
        string model
        string serial_number
        int supplier_id FK
        date purchase_date
        numeric purchase_price
        int status_id FK
        int department_id FK
        int employee_id FK
        date warranty_until
        text notes
    }
    ACTION_TYPES {
        int action_type_id PK
        string name
    }
    EQUIPMENT_HISTORY {
        int history_id PK
        int equipment_id FK
        int action_type_id FK
        int employee_id FK
        int department_id FK
        timestamp action_date
        text comment
    }
```

### 🚀 Quick Start

**1. Database**

```bash
cd db
chmod +x init_db.sh
./init_db.sh postgres equipment_db
```

**2. Python environment**

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**3. Configure connection**

```bash
cp .env.example .env
# edit DATABASE_URL with your PostgreSQL credentials
```

**4. Run**

```bash
python run.py
```

App available at **http://localhost:5000** 🎉

### 🗃️ Project Structure

```
equipment_system/
├── app/
│   ├── __init__.py        # Flask app factory
│   ├── models.py          # SQLAlchemy models
│   ├── routes.py          # routes: CRUD, search, statistics
│   ├── templates/         # HTML templates
│   └── static/css/        # styles
├── db/
│   ├── schema.sql         # DDL: tables, relations, triggers, view
│   ├── seed.sql           # sample data
│   ├── example_queries.sql# analytical query examples
│   └── init_db.sh         # DB init script
├── run.py
├── requirements.txt
└── .env.example
```

### 🔒 Data Integrity

- Primary/foreign keys with explicit `ON UPDATE` / `ON DELETE` rules
- `UNIQUE` on inventory number, serial number, reference names
- `CHECK` constraints (e.g. `purchase_price >= 0`)
- `trg_equipment_change` trigger — automatic history logging
- `v_equipment_full` view — single source for reporting queries

### 💬 Contact

Questions, bugs, suggestions — reach out on Telegram: **[@skreamdead](https://t.me/skreamdead)**

---

<div align="center">

Made with ☕ and a lot of `SELECT * FROM`

</div>

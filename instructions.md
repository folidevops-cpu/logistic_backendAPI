# 📦 Logistics Platform Implementation Instructions

This document provides structured implementation steps for building a logistics platform with pickup points, shipments, and a **support ticketing system** using **FastAPI (Backend)**, **Nuxt.js (Customer App)**, and **Vue.js (Admin Dashboard App)**.  
Use the checkboxes `[ ]` and `[x]` to track progress.

---

## 1. Backend (FastAPI)

### 1.1 Project Setup
- [x] Initialize FastAPI project (`app/` folder)
- [x] Install dependencies (`fastapi`, `uvicorn`, `sqlalchemy`, `alembic`, `python-jose`, `passlib`, `pydantic`, `psycopg2-binary`)
- [x] Setup `.env` for secrets and DB config
- [x] Configure PostgreSQL database (optionally with PostGIS)

### 1.2 Core Modules
1. **Auth**
   - [x] `POST /auth/register`
   - [x] `POST /auth/login`
   - [x] `GET /users/me` (implemented in users router)

2. **Users**
   - [x] `GET /users/` (admin only)
   - [x] `GET /users/{id}` (admin only)
   - [x] `PUT /users/{id}` (admin only, update role/status)
   - [x] `DELETE /users/{id}` (admin only, deactivate)

3. **Pickup Points**
   - [x] `GET /pickup-points/`
   - [x] `POST /pickup-points/` (admin only)
   - [x] `PUT /pickup-points/{id}` (admin only)
   - [x] `DELETE /pickup-points/{id}` (admin only)

4. **Shipments**
   - [x] `POST /shipments/` (customer creates)
   - [x] `GET /shipments/` (admin: all; customer: their own via `/shipments/my`)
   - [x] `GET /shipments/{shipment_id}` (by ID, not tracking number)
   - [x] `PUT /shipments/{shipment_id}/status` (admin only)

5. **Tracking**
   - [x] `GET /tracking/{tracking_number}` (public tracking)
   - [x] `POST /tracking/{tracking_number}/update` (admin only)

6. **Payments**
   - [x] `POST /payments/intent` (create payment intent)
   - [x] `POST /payments/{payment_id}/process` (confirm payment)

7. **Tickets (Support System)**
   - [x] `POST /tickets/` (customer create)
   - [x] `GET /tickets/mine` (customer list)
   - [x] `GET /tickets/{id}` (customer view)
   - [x] `GET /tickets/` (admin list)
   - [x] `PUT /tickets/{id}` (admin update/assign)
   - [x] `POST /tickets/{id}/close` (admin close)

8. **Reports (Admin)**
   - [x] `GET /reports/shipments`
   - [x] `GET /reports/revenue`
   - [x] `GET /reports/tickets`

### 1.3 Security
- [x] Middleware for role-based access (`customer` vs `admin`)
- [x] CORS for `mylogistics.com` and `admin.mylogistics.com`

---

## 2. Customer App (Nuxt.js)

### 2.1 Setup
- [ ] Initialize Nuxt.js 4 project with TailwindCSS
- [ ] Install dependencies: `@pinia/nuxt`, `axios`

### 2.2 Pages
- [ ] `/register` → Register form (`POST /auth/register`)
- [ ] `/login` → Login form (`POST /auth/login`)
- [ ] `/shipments/create` → Shipment creation form
- [ ] `/track/[tracking_number]` → Track shipment
- [ ] `/tickets` → Customer’s support tickets
- [ ] `/tickets/create` → Create support ticket
- [ ] `/tickets/[id]` → Ticket details

### 2.3 Components
- [ ] `PickupPointSelector.vue`
- [ ] `ShipmentForm.vue`
- [ ] `StatusTimeline.vue`
- [ ] `PaymentForm.vue`
- [ ] `TicketForm.vue`
- [ ] `TicketList.vue`

### 2.4 State Management (Pinia)
- [ ] Auth store
- [ ] Shipments store
- [ ] Pickup points store
- [ ] Tickets store

---

## 3. Admin Dashboard App (Vue.js)

### 3.1 Setup
- [ ] Initialize Vue.js 3 project (Vite)
- [ ] Install dependencies: `axios`, `pinia`, `vue-router`, `tailwindcss`, `chart.js`
- [ ] Configure `.env` with `VITE_API_URL`

### 3.2 Authentication
- [ ] `/login` page
- [ ] Store JWT in Pinia
- [ ] Router guards for `admin` role

### 3.3 Layout
- [ ] Sidebar navigation (Shipments, Pickup Points, Tickets, Users, Reports)
- [ ] Topbar with user info and logout
- [ ] Main content area for views

### 3.4 Features
1. **Shipments**
   - [ ] `/shipments` list view
   - [ ] `/shipments/:tracking_number` detail view
   - [ ] Update shipment status

2. **Pickup Points**
   - [ ] `/pickup-points` list view
   - [ ] `/pickup-points/create`
   - [ ] `/pickup-points/:id/edit`
   - [ ] Delete pickup point

3. **Tickets**
   - [ ] `/tickets` list view
   - [ ] `/tickets/:id` detail view
   - [ ] Update/close ticket

4. **Users**
   - [ ] `/users` list view
   - [ ] Update roles/status
   - [ ] Deactivate accounts

5. **Reports**
   - [ ] `/reports` charts (shipments, revenue, tickets)

---

## 4. Deployment Plan
- [ ] Deploy **FastAPI** to `api.mylogistics.com` (Docker + Gunicorn/Uvicorn)
- [ ] Deploy **Customer App (Nuxt.js)** to `mylogistics.com`
- [ ] Deploy **Admin App (Vue.js)** to `admin.mylogistics.com`
- [ ] Configure CORS in FastAPI

---

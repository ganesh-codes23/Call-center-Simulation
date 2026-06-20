# Call Centre Pro Simulation

## Overview

Call Centre Pro is a workforce simulation and performance management platform designed to replicate the day-to-day operations of a customer support center. The system allows employees to handle simulated customer calls, track performance metrics, receive assignments from team leads, and progress through a performance-based evaluation system.

The platform also provides management tools for team leads to monitor employee activity, assess productivity, assign monthly goals, and evaluate overall team performance.

---

## Why This Project?

Training new employees in a real call center environment can be costly and risky. Organizations need a controlled environment where agents can practice handling customer interactions, improve response quality, and be evaluated before working with real customers.

This project simulates that environment by creating a virtual call center where employees can gain experience, build performance records, and receive feedback through a structured workflow.

---

## How It Works

1. Users log in as either an Employee or Team Lead.
2. Employees receive simulated customer scenarios.
3. Each call interaction is recorded and evaluated.
4. Performance scores are calculated based on successful resolutions.
5. Employees move through different evaluation stages:

   * Probation
   * Permanent
   * Terminated
6. Team Leads monitor employee statistics and progress.
7. Monthly tasks and goals can be assigned to employees.
8. Notifications and messages are delivered through the internal inbox system.
9. Historical call records are stored for future analysis.

---

## Key Features

* Role-Based Authentication
* Employee and Team Lead Dashboards
* Simulated Customer Call Handling
* Performance Evaluation System
* Call History Tracking
* Team Monitoring
* Monthly Task Assignment
* Internal Messaging System
* Profile Management
* Performance Analytics
* Company Profit Tracking
* SQLite Database Integration
* Responsive User Interface

---

## Project Structure

```text
call-centre-pro/
│
├── app.py
├── logic.c
├── run_online.py
├── call_center.db
│
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── handle_call.html
│   ├── history.html
│   ├── team.html
│   ├── assign_task.html
│   ├── inbox.html
│   ├── profile.html
│   └── base.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── uploads/
│
└── README.md
```

---

## System Architecture

```text
Employee / Team Lead
          │
          ▼
     Flask Backend
          │
 ┌────────┼────────┐
 │        │        │
 ▼        ▼        ▼
Call   Task    Inbox
Logic  Module  Module
 │
 ▼
C Performance Engine
 │
 ▼
SQLite Database
```

---

## Technologies Used

### Backend

* Python
* Flask
* SQLite
* SQLAlchemy

### Frontend

* HTML5
* CSS3
* JavaScript

### Core Logic

* C Programming
* DLL Integration Concept

---

## Real-World Applications

* Call Center Training Platforms
* Employee Assessment Systems
* Workforce Performance Monitoring
* Customer Support Training
* HR Evaluation Simulators
* Team Productivity Tracking

---

## Future Improvements

* Voice-Based Call Simulation
* AI Customer Interaction Engine
* Advanced Analytics Dashboard
* Multi-Team Management
* Performance Prediction Models
* Email and SMS Notifications
* Cloud Deployment Support

---

## Author

Sree Ganesh M

Computer Science and Engineering

M. Kumarasamy College of Engineering

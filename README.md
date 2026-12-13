# College Lost & Found Management System

A web-based Lost & Found Management System developed using **Python Flask and MySQL** to simplify the process of reporting, discovering, and recovering lost belongings within a college campus.

The application provides separate interfaces for students and administrators. Students can report lost or found items, browse reported belongings, submit claims, and track their claim history. Administrators can review reports, manage claims, approve or reject requests, and identify potential matches between lost and found items.

---

## 1. Project Overview

In a college environment, students frequently lose personal belongings such as ID cards, wallets, electronic devices, books, and other valuables.

Traditionally, lost belongings are reported through notice boards, messaging groups, or by contacting college administration. These approaches can make it difficult to maintain organized records, identify matching items, and track ownership claims.

This project addresses the problem by providing a centralized digital platform where students can report lost and found belongings and administrators can manage the recovery process.

### Key Objectives

- Provide a centralized platform for lost and found item reporting.
- Allow students to report missing belongings and items they have found.
- Enable students to browse available found-item reports.
- Allow students to submit ownership claims.
- Provide administrators with tools to review and process claims.
- Maintain organized records of lost and found reports.
- Automate the identification of potential lost-and-found matches using database procedures.

---

## 2. Key Features

### Student Module

**1. Student Registration**
- Register using name, email, and phone number.
- Store student information in the MySQL database.
- Prevent duplicate email or phone registrations through database constraints.

**2. Student Login**
- Authenticate students using their registered email and phone number.
- Maintain login sessions using Flask sessions.
- Redirect authenticated students to their dashboard.

**3. Student Dashboard**
- Display the student's lost and found reporting history.
- Retrieve history using the `GetStudentHistory` stored procedure.

**4. Report Lost Items**

Students can submit details about missing belongings:
- Item name.
- Description.
- Category.
- Last known location.
- Date lost.

The application creates an item record and associates it with a lost report.

**5. Report Found Items**

Students can report belongings they have discovered.

The form captures:
- Item name.
- Description.
- Category.
- Location where the item was found.
- Date found.

The information is stored in the Item and FoundReport tables.

**6. Browse Found Items**

Students can browse items reported by other students.

The application retrieves:
- Item name.
- Description.
- Category.
- Location.
- Date found.
- Name of the student who reported the item.

The results are ordered by the most recent found date.

**7. Submit Claims**

When students identify an item they believe belongs to them, they can submit a claim.


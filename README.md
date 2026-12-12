🎫 KRSNA Service Desk
An IT helpdesk ticket management & analysis web application.

Customers raise support tickets → Admins assign them to the right person → Employees resolve them → Everyone stays updated.

💡 What is this project?
In most offices, IT problems arrive as emails, phone calls or hallway conversations — and then get forgotten.

KRSNA Service Desk replaces that with a single, simple workspace:

A user raises a ticket and instantly gets a ticket number to track it with.
An administrator sees every open ticket and assigns it to a support employee.
The employee works on the issue, keeps the customer updated through a private chat, and closes the ticket when it's done.
Everyone receives notifications at every step, and the admin gets reports showing how many tickets there are, who is handling them, and how quickly they were resolved.
Simple idea, real workflow, completely usable.

🌐 Demo logins
Role	Email	Password
🛡️ Admin	admin@krsna.com	Admin@12345
👷 Employee 1	employee01@krsna.com	Employee@123
👷 Employee 2 – 10	employee02@krsna.com … employee10@krsna.com	Employee@123
🙋 Customer	Sign up yourself — no pre-made account needed	your choice
Customers register on their own, exactly like a real end-user would.

✨ Features
🙋 For Customers
Create an account and log in with your own email and password
Raise a ticket — choose a category, describe the issue, set a priority
Receive a ticket number (for example HD-2026-0001) to track it
Follow the live status of every ticket you raised
Chat privately with the employee working on your ticket
Get notified whenever something changes
👷 For Employees (support staff)
A personal queue showing only the tickets assigned to you
Update the ticket status as work progresses
Chat privately with the customer who raised the ticket
See the full activity history of every ticket
🛡️ For Administrators
See every ticket in the organisation at a glance
Assign tickets to any of the 10 support employees
Create and deactivate user accounts, manage ticket categories
Dashboard summary: Customers · Employees · Total tickets · Open · In progress · Unsolved · Solved/Closed
Analytics & reports — ticket volume, priority mix, workload per employee, average resolution time, CSV export
View any ticket conversation for oversight
👥 For everyone
🔔 Notifications on ticket creation, assignment, status change and new messages
📜 Complete history of what happened on every ticket
🎨 Clean, light, responsive interface that works on a laptop screen
🔄 How a ticket moves
text

Customer raises a ticket  →  Admin assigns an employee  →  Employee works on it
                                                                     ↓
                                        Resolved / Unsolved  →  Closed
A ticket follows a clear, controlled lifecycle:

Status	Meaning
Open	New ticket, waiting to be picked up
In Progress	An employee is actively working on it
Unsolved	The issue could not be fixed at this stage
Resolved	The issue has been fixed
Closed	The ticket is finished (can be re-opened if needed)
Status changes are controlled, so a ticket can never jump into a wrong state, and the status option is never selected automatically — you always choose deliberately.

🔐 Who can do what
Customer	Employee	Admin
Raise tickets	✅	✅	✅
Track own tickets	✅	—	✅ (all)
See assigned tickets	—	✅	✅ (all)
Assign tickets	❌	❌	✅
Update ticket status	❌	✅	✅
Private ticket chat	✅	✅	✅
Manage users & categories	❌	❌	✅
View analytics	❌	❌	✅
🚀 Running the app locally
You only need Python 3.11 installed.

Download the project files (or save this repository to your computer).
Open a terminal in the project folder.
Install the requirements:
Bash

pip install -r requirements.txt
Start the application:
Bash

streamlit run app.py
The app opens at http://localhost:8501.

No database setup is required — on the first run the application automatically creates its database and prepares the demo admin, the 10 employee accounts and the ticket categories. To start from scratch, simply delete 
helpdesk.db
 and run again.

Prefer MySQL in production? Set a DATABASE_URL environment variable and the same application will use it instead.

☁️ Running it online (free)
Upload the project to a GitHub repository (keep all files at the top level of the repository).
Sign in at share.streamlit.io with GitHub.
Choose New app → select your repository → set the main file to 
app.py
.
In Advanced settings, choose Python 3.11.
Click Deploy — the app is live in a few minutes at a public link.
🛠️ Built with
Python · Streamlit · SQL (SQLite by default, MySQL optional) · pandas · Plotly · bcrypt · pytest


🗺️ Planned improvements
Email / SMS notifications
File attachments on tickets
Response-time (SLA) alerts
Search and saved filters
Self-service knowledge base

👤 Author
KRSNA — @krsna1419

📄 License
Open source — free to use and learn from.

<div align="center">
KRSNA Service Desk — IT support workspace.

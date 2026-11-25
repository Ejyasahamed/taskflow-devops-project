# TechNova TaskFlow &ndash; Modern Task Management Web Application

> **A lightweight, beginner-friendly Task Management Website built with Python Flask, SQLite, and Bootstrap 5, complete with production-ready DevOps automation (Docker, Docker Compose, Jenkins CI/CD, and Terraform for AWS EC2).**

---

## 📌 Features

1. **Modern Responsive Homepage**
   - Clean, mobile-friendly interface built with Bootstrap 5 and Bootstrap Icons.
   - Real-time KPI summary cards: Total Tasks, Pending, In Progress, Completed.
   - Filter tasks by **Status** (*All, Pending, In Progress, Completed*) and **Priority** (*Low, Medium, High*).
   - Instant search keyword filter and flexible sorting options (*Newest, Oldest, Due Date, Priority*).
2. **Add New Task**
   - Interactive modal or form with title, detailed description, priority, status, and due date.
   - Server-side and client-side validation to ensure required fields are completed.
3. **Display All Tasks**
   - Structured dashboard table with priority badges, status indicators, and due dates.
   - Helpful empty state message with quick call-to-action when no tasks are found.
4. **Edit Task Details**
   - Fast in-page modal editor for seamless updates.
   - Dedicated fallback edit route (`/tasks/<id>/edit`) for direct links.
5. **Delete Tasks**
   - Safe deletion with interactive confirmation modal to avoid accidental data loss.
6. **Update Task Status**
   - One-click quick status dropdown or toggle on task rows (Pending &rarr; In Progress &rarr; Completed).
7. **SQLite Database Storage**
   - Lightweight, zero-config SQLite database (`tasks.db`) using Python's built-in `sqlite3`.
   - Automatic database and schema initialization on startup.
8. **REST API & Health Check**
   - JSON endpoints (`/api/tasks`, `/api/tasks/<id>`) for programmatic integration.
   - `/health` endpoint for Docker container and Jenkins deployment health checks.

---

## 🛠️ Technology Stack

| Layer | Technology | Description |
| :--- | :--- | :--- |
| **Backend** | Python 3 + Flask | Clean, lightweight, beginner-friendly web framework |
| **Frontend** | HTML5, CSS3, Bootstrap 5, Vanilla JS | Modern responsive UI with zero heavy node dependencies |
| **Database** | SQLite 3 | Embedded, lightweight relational database |
| **Testing** | Pytest | Comprehensive unit and integration test suite |
| **Containerization** | Docker & Docker Compose | Container packaging with persistent volume storage |
| **CI/CD** | Jenkins | Automated pipeline: Checkout &rarr; Test &rarr; Build &rarr; Deploy |
| **IaC** | Terraform | Infrastructure as Code provisioning for AWS EC2 |
| **Cloud Hosting** | AWS EC2 (Ubuntu 22.04 LTS) | Virtual server hosting Docker container |

---

## 📂 Project Structure

```text
technova_flask_app/
├── app.py                     # Main Flask application and HTTP route handlers
├── database.py                # SQLite database helper, schema & CRUD queries
├── Dockerfile                 # Multi-stage/slim container definition with healthcheck
├── docker-compose.yml         # Compose configuration with persistent SQLite volume
├── Jenkinsfile                # Declarative CI/CD pipeline (Checkout, Test, Build, Deploy)
├── main.tf                    # Terraform AWS EC2 infrastructure resource declarations
├── variables.tf               # Terraform input variables
├── outputs.tf                 # Terraform output values (IP, URLs, SSH command)
├── terraform.tfvars.example   # Example Terraform variables file
├── user_data.sh               # EC2 bootstrap script (installs Docker & runs app)
├── pytest.ini                 # Pytest test discovery configuration
├── requirements.txt           # Python application dependencies
├── README.md                  # Comprehensive setup and usage guide
├── static/
│   ├── css/
│   │   └── style.css          # Custom styling and badge enhancements
│   └── js/
│       └── app.js             # Client-side modal triggers and interactions
├── templates/
│   ├── base.html              # Base HTML template with navbar, footer, modals
│   ├── index.html             # Homepage dashboard & task management list
│   └── edit_task.html         # Dedicated edit page
└── tests/
    └── test_app.py            # Automated unit and integration test suite
```

---

## 🚀 Getting Started Locally

### Prerequisites
- Python 3.9+ (Python 3.11 or 3.13 recommended)
- `pip` (Python package manager)

### 1. Clone the Repository
```bash
git clone https://github.com/manasvi-kakar/technova_flask_app.git
cd technova_flask_app
```

### 2. Create and Activate Virtual Environment
- **On Linux / macOS:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```
- **On Windows (PowerShell):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

Open your browser and navigate to:
👉 **[http://localhost:5000](http://localhost:5000)**

---

## 🧪 Running Automated Tests

Run the full pytest test suite (covers database CRUD, web routes, API endpoints, validations, and filters):

```bash
pytest -v
```

---

## 🐳 Running with Docker

### Build the Docker Image
```bash
docker build -t technova-task-manager .
```

### Run the Container
Run the container and mount a named volume so task data persists:
```bash
docker run -d \
  --name task-manager \
  --restart unless-stopped \
  -p 5000:5000 \
  -v task_data:/app/data \
  technova-task-manager
```

Access the app at: **http://localhost:5000**

---

## 📦 Running with Docker Compose

Docker Compose manages container build, port mapping, and SQLite volume persistence in a single command:

### Start the Service
```bash
docker compose up -d --build
```

### View Live Logs
```bash
docker compose logs -f
```

### Check Container Status & Health
```bash
docker compose ps
```

### Stop the Service
```bash
docker compose down
```

---

## 🔄 CI/CD Pipeline (Jenkinsfile)

The repository includes a declarative `Jenkinsfile` structured into 4 sequential stages:

```
[ Checkout ] ──► [ Test (pytest) ] ──► [ Docker Build ] ──► [ Deployment ]
```

1. **Checkout**: Pulls the latest commit from the Git repository.
2. **Test**: Creates a clean Python environment, installs dependencies, and runs `pytest -v`.
3. **Docker Build**: Builds the container image tagged with `${BUILD_NUMBER}` and `latest`.
4. **Deployment**: Safely replaces running containers, maps port 5000, attaches persistent volume `task_data`, and verifies application health via `/health`.

---

## ☁️ Infrastructure as Code with Terraform (AWS EC2)

The Terraform configuration provisions an AWS EC2 instance running Ubuntu 22.04, configures security groups, generates an SSH keypair, and executes `user_data.sh` to install Docker and run the application.

### Prerequisites
- [Terraform CLI](https://developer.hashicorp.com/terraform/downloads) (>= 1.0)
- Configured AWS credentials (`aws configure` or environment variables `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`).

### Provisioning Steps

1. **Initialize Terraform:**
   ```bash
   terraform init
   ```

2. **Review the Execution Plan:**
   ```bash
   terraform plan
   ```

3. **Apply & Deploy Infrastructure:**
   ```bash
   terraform apply -auto-approve
   ```

4. **Outputs:**
   Upon completion, Terraform outputs:
   - `ec2_public_ip`: Public IP of the EC2 instance.
   - `task_manager_url`: Direct URL (`http://<IP>:5000`).
   - `ssh_command`: SSH login command using the generated `.pem` key.

5. **Tear Down Infrastructure:**
   ```bash
   terraform destroy -auto-approve
   ```

---

## 🌐 REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Homepage dashboard with task statistics and task list |
| `POST` | `/tasks/new` | Create a new task (accepts form data or JSON) |
| `GET` | `/tasks/<id>/edit` | Render edit task page or return JSON (`?format=json`) |
| `POST` | `/tasks/<id>/edit` | Update task details (title, description, priority, due date) |
| `POST` | `/tasks/<id>/status` | Update only task status (`Pending`, `In Progress`, `Completed`) |
| `POST` | `/tasks/<id>/delete` | Delete task by ID |
| `GET` | `/api/tasks` | JSON list of tasks with filter queries (`status`, `priority`, `search`) |
| `GET` | `/api/tasks/<id>` | JSON details of a single task |
| `GET` | `/health` | Health check endpoint returning status 200 and JSON service health |

---

## 👥 Team Members

| Name | Role |
| :--- | :--- |
| **Manasvi Kakar** | DevOps, DockerHub, Docker containerisation, Git |
| **Anshika Rai** | CI/CD with Jenkins for AWS & Jenkins pipeline plugin |
| **Isha Jain** | Jenkins configuration, AWS credentials plugin |
| **Sumit** | AWS support, AWS EC2, Jenkins Configuration |
| **Lakshay Yadav** | Terraform EC2 creation, image registry, testing |

---

## 🙏 Acknowledgements

Thanks to mentors and Xebia for guidance on this DevOps Internship Project.

---

## 📄 License

This project is for educational and internship purposes.

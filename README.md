DGP1.eyJ2IjoxLCJyIjoiMjMyMTY5IiwibiI6IlNoaXZhbSBBbmlsIFRyaXBhdGhpIiwicyI6MTc5NzIyODE0OTA0NiwiYSI6eyJhMSI6IjI3MzM1MyIsImEyIjoiNjI1OTcuMDYiLCJhMyI6IjI0IiwiYTQiOiIzMy4wOSIsImE1IjoiTUgxMTYxLTMsTUg2NDI1LTEsTUg4MzI3LTEsTUg5OTI2LTIiLCJhNiI6Ijg3IiwiYTciOiIyMCJ9LCJ0Ijp7ImExIjpbOTQ5NjA3OCw5NDk5MDgyXSwiYTIiOls5NTE1ODU3LDk1MTU4NTddLCJhMyI6Wzk1MjMzNjYsOTU3MDI3NF0sImE0IjpbOTUyNjY4Niw5NTI3NjYxXSwiYTUiOls5NTY1MDAwLDk1NjUwMDBdLCJhNiI6Wzk4ODgxMTEsOTg4ODIzMF0sImE3IjpbOTg5MjcwNiw5ODkyOTg5XX0sImNyIjo5NTg3OTE5LCJnIjo5OTExMjM5fQ.lcoz4q
\# Telecom Network Monitoring \& Incident Detection System

A real-time telecom network monitoring and incident detection platform designed to process network KPI data, monitor cell-site performance, identify network anomalies, and detect sleeping cells.

The system provides centralized network visibility through an interactive dashboard backed by a FastAPI backend and MongoDB database.

\---

\## Overview

Telecom networks generate large volumes of performance data every day. Monitoring this data manually makes it difficult to identify network degradation, abnormal traffic patterns, and service interruptions.

This project aims to automate network monitoring through a data processing pipeline, KPI analysis, incident detection, and centralized visualization.

The platform processes telecom KPI datasets, analyzes network performance, identifies potential incidents, and provides actionable monitoring insights.

\## Key Features

\- \*\*Network Monitoring:\*\* Monitor overall network health and cell-site performance.

\- \*\*KPI Analysis:\*\* Analyze traffic, latency, PRB utilization, and other network performance indicators.

\- \*\*Incident Detection:\*\* Identify abnormal network conditions and generate incidents.

\- \*\*Sleeping Cell Detection:\*\* Detect cells showing abnormal or unusually low traffic activity.

\- \*\*Data Processing Pipeline:\*\* Process large CSV datasets with validation, deduplication, and late-data handling.

\- \*\*MongoDB Integration:\*\* Store and retrieve network monitoring information.

\- \*\*Interactive Dashboard:\*\* Visualize network metrics, incidents, and performance trends.

\- \*\*REST API:\*\* Expose monitoring functionality through FastAPI endpoints.

\## Technology Stack

| Layer | Technology |

|---|---|

| Frontend | React.js, Vite |

| Programming Language | Python, JavaScript |

| Backend | FastAPI |

| Database | MongoDB |

| Data Processing | Pandas, Python |

| Data Visualization | Recharts |

| API Communication | Axios |

| Testing | Pytest |

| Version Control | Git \& GitHub |

| Containerization | Docker |

\## Project Architecture

```text

telecom-network-monitor/

│

├── backend/

│   ├── app/

│   │   ├── api/

│   │   │   └── v1/

│   │   │       ├── router.py

│   │   │       └── endpoints/

│   │   │           ├── overview.py

│   │   │           ├── traffic.py

│   │   │           ├── incidents.py

│   │   │           ├── cells.py

│   │   │           └── sleeping\_cells.py

│   │   │

│   │   ├── pipeline/

│   │   ├── detection/

│   │   ├── services/

│   │   ├── models/

│   │   ├── schemas/

│   │   ├── database/

│   │   ├── utils/

│   │   ├── main.py

│   │   └── config.py

│   │

│   ├── tests/

│   ├── requirements.txt

│   └── Dockerfile

│

├── frontend/

│   ├── public/

│   ├── src/

│   │   ├── components/

│   │   ├── pages/

│   │   ├── services/

│   │   ├── hooks/

│   │   ├── utils/

│   │   ├── App.jsx

│   │   ├── main.jsx

│   │   └── index.css

│   │

│   ├── package.json

│   └── vite.config.js

│

├── data/

│   ├── raw/

│   │   ├── kpi\_5min.csv

│   │   ├── cells.csv

│   │   ├── maintenance.csv

│   │   └── data\_dictionary.md

│   │

│   └── processed/

│

├── scripts/

│   ├── run\_pipeline.py

│   └── benchmark\_pipeline.py

│

├── docs/

│   └── architecture.md

│

├── .env.example

├── .gitignore

├── README.md

└── docker-compose.yml

```

\## System Modules

\### 1. Data Ingestion Pipeline

Responsible for reading and processing raw telecom KPI datasets.

Key responsibilities:

\- CSV data ingestion.

\- Data validation.

\- Duplicate record identification.

\- Late-arriving data handling.

\- Stream processing.

\- Parallel processing.

\### 2. Network Performance Analysis

Analyzes network performance indicators to understand network behavior.

Key monitoring metrics:

\- Network traffic.

\- Latency.

\- PRB utilization.

\- Network availability.

\- Cell-level performance.

\### 3. Incident Detection

Identifies abnormal network conditions and generates incidents for further investigation.

Incident monitoring includes:

\- Incident classification.

\- Severity identification.

\- Cell-level incident tracking.

\- Network performance anomalies.

\### 4. Sleeping Cell Detection

Identifies potentially inactive or underperforming cells based on network traffic behavior and configured detection logic.

\### 5. Dashboard and Visualization

Provides a centralized interface for monitoring:

\- Network health.

\- KPI performance.

\- Cell-site information.

\- Active incidents.

\- Sleeping cells.

\- Historical performance trends.

\## Dataset

The project uses CSV-based telecom network datasets.

| Dataset | Description |

|---|---|

| kpi_5min.csv | Network KPI measurements at five-minute intervals |

| cells.csv | Cell and site reference information |

| maintenance.csv | Scheduled maintenance information |

The datasets are used for network performance analysis, incident detection, and maintenance-aware monitoring.

\## Installation and Setup

\### Prerequisites

Install the following:

\- Python 3.10+

\- Node.js and npm

\- MongoDB

\- Git

\### 1. Clone Repository

```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd telecom-network-monitor

```

\### 2. Backend Setup

Navigate to backend:

```bash

cd backend

```

Create virtual environment:

```bash

python -m venv venv

```

Activate on Windows CMD:

```cmd

venv\\Scripts\\activate

```

Install dependencies:

```bash

pip install -r requirements.txt

```

Configure environment variables using the root `.env.example` as a reference.

Ensure MongoDB is running and configured correctly.

Start FastAPI:

```bash

uvicorn app.main:app --reload

```

Backend API documentation:

```text

http://127.0.0.1:8000/docs

```

\### 3. Frontend Setup

Open another terminal:

```bash

cd frontend

```

Install dependencies:

```bash

npm install

```

Start development server:

```bash

npm run dev

```

Open the local Vite URL displayed in the terminal.

\## API Modules

The backend API is organized into the following modules:

| Endpoint Module | Responsibility |

|---|---|

| Overview | Network overview and summary metrics |

| Traffic | Network traffic analytics |

| Incidents | Incident information and monitoring |

| Cells | Cell-level monitoring |

| Sleeping Cells | Sleeping cell detection results |

Refer to the FastAPI Swagger documentation for the actual available API routes and request schemas.

\## Testing

The backend uses Pytest for automated testing.

Run tests from the backend directory:

```bash

pytest -v

```

\## Future Enhancements

\- Real-time network monitoring.

\- Advanced anomaly detection.

\- Predictive network failure analysis.

\- Interactive network topology visualization.

\- Automated alert notifications.

\- Historical KPI trend analysis.

\- Docker-based deployment.

\- Advanced network performance reporting.

\## Project Goals

The primary goals of this project are:

1\. Automate telecom network KPI monitoring.

2\. Identify abnormal network behavior.

3\. Improve incident detection and visibility.

4\. Detect potentially sleeping cells.

5\. Build a scalable and maintainable monitoring architecture.

6\. Provide actionable insights through an enterprise dashboard.

\## Author

\*\*Shivam Anil Tripathi\*\*

B.Tech – Computer Engineering

GitHub: \[ShivamTriapthi](https://github.com/ShivamTriapthi)

\---

\## License

This project is developed for educational, learning, and portfolio purposes.

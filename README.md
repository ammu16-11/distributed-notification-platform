# Distributed Notification Platform

A backend system designed to process notifications asynchronously using **FastAPI**, **Apache Kafka**, **PostgreSQL**, **Redis**, and **Docker**.

The platform separates notification creation from notification processing, allowing requests to be accepted quickly while background workers handle processing independently.

---

## Overview

In a traditional application, processing every notification directly inside an API request can increase response time and make the application more dependent on the availability of the processing component.

This project addresses that problem using an event-driven architecture. The API stores notification details in PostgreSQL and publishes an event to Kafka. A separate worker service consumes the event, processes the notification, and updates its status in the database.

---

## Technologies Used

| Technology | Purpose |
| :--- | :--- |
| **Python** | Backend development |
| **FastAPI** | Building REST APIs |
| **Apache Kafka** | Event streaming and message handling |
| **PostgreSQL** | Persistent notification storage |
| **Redis** | Rate limiting |
| **Docker** | Containerization |
| **Docker Compose** | Managing multiple services |
| **Prometheus** | Metrics collection |
| **Grafana** | Monitoring and visualization |

---

## Architecture

```text
              CLIENT
                 |
                 v
          FASTAPI SERVER
                 |
                 v
               REDIS
          (Rate Limiting)
                 |
                 v
             POSTGRESQL
         (Store Notification)
                 |
                 v
               KAFKA
        (Notification Event)
                 |
                 v
           WORKER SERVICE
        (Consume and Process)
                 |
                 v
             POSTGRESQL
          (Update Status)
```

Prometheus collects application metrics, which can be visualized using Grafana.

---

## How It Works

1. The client sends a notification request to the FastAPI application.
2. FastAPI validates the request and applies rate limiting through Redis.
3. The notification is stored in PostgreSQL with an initial status of `PENDING`.
4. The API publishes a notification event to the Kafka topic.
5. The worker service consumes the event from Kafka.
6. The worker processes the notification independently.
7. The notification status is updated in PostgreSQL to `SENT` or `FAILED`, depending on the processing result.

---

## Key Features

- REST API for creating and retrieving notifications.
- Asynchronous notification processing using Kafka.
- Independent worker service for background processing.
- PostgreSQL integration for persistent storage.
- Redis-based rate limiting.
- Retry handling for failed processing attempts.
- Dead Letter Queue (DLQ) handling for exhausted retries.
- Bulk notification processing endpoint.
- Prometheus metrics for application monitoring.
- Grafana integration for visualization.
- Docker Compose-based service management.

> **Note:** The current worker implementation demonstrates notification processing. Integration with an external email or SMS provider is not included.

---

## Project Structure

```text
distributed-notification-platform/
├── notification-api/         # FastAPI application and Dockerfile
├── worker-service/           # Kafka consumer/worker service and Dockerfile
├── docker-compose.yml        # Multi-service container orchestration
├── prometheus.yml            # Prometheus scrape configuration
├── .env.example              # Environment variable template
├── .gitignore                # Ignored files and secrets
└── README.md                 # Project documentation
```

---

## Getting Started

### Prerequisites

Install the following:
- Python
- Docker Desktop
- Git
- Visual Studio Code (recommended)

### 1. Clone the Repository

```bash
git clone [https://github.com/ammu16-11/distributed-notification-platform.git](https://github.com/ammu16-11/distributed-notification-platform.git)
```

### 2. Open the Project

```bash
cd distributed-notification-platform
```

### 3. Configure Environment Variables

Create a local `.env` file in the project root using `.env.example` as a reference and configure your own database credentials:

```env
DB_HOST=postgres
DB_PORT=5432
DB_NAME=notification_db
DB_USER=your_username
DB_PASSWORD=your_password
```

> Do not upload your actual `.env` file to GitHub.

### 4. Start the Application

Make sure Docker Desktop is running, then execute:

```bash
docker compose up -d --build
```

This builds the application images and starts the configured services.

### 5. Check Running Containers

```bash
docker compose ps
```

### 6. View Application Logs

```bash
docker compose logs -f
```

To view worker-specific logs:

```bash
docker compose logs -f worker-service
```

---

## API Documentation

Once the application is running, access the interactive FastAPI documentation:

- **Swagger UI:** http://localhost:8000/docs

### Available API Operations

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/notifications` | Create a notification |
| `GET` | `/notifications/{id}` | Retrieve notification details |

### Example Request

```json
{
  "message": "Your order has been shipped!"
}
```

A successful request initially returns a notification with a `PENDING` status. The worker processes the event and updates the status.

---

## Monitoring

The project includes monitoring components accessible at the following URLs:

| Component | URL |
| :--- | :--- |
| **FastAPI Documentation** | http://localhost:8000/docs |
| **Prometheus Metrics** | http://localhost:8000/metrics |
| **Prometheus Dashboard** | http://localhost:9090 |
| **Grafana Dashboard** | http://localhost:3000 |

---

## Running the Complete Flow

To test the notification processing workflow:

1. Start all services using Docker Compose.
2. Open the FastAPI Swagger documentation.
3. Send a `POST` request to `/notifications`.
4. Check the notification response.
5. Observe the worker logs to verify event processing.
6. Check PostgreSQL to verify the updated notification status.

---

## Stopping the Application

To stop the containers:

```bash
docker compose down
```

This stops and removes the containers without deleting persistent database volumes.

---

## Future Improvements

- Integration with real email and SMS providers.
- Authentication and user management.
- Improved notification scheduling.
- More advanced monitoring and alerting.
- Scalable worker deployment.
- Cloud deployment and CI/CD integration.

---

## Author

**Amulya**  
GitHub: [@ammu16-11](https://github.com/ammu16-11)

*Built as a backend engineering project to explore asynchronous processing, event-driven architecture, distributed services, and containerization.*

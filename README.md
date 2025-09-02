# 🚗 ALPR System

An enterprise-grade Automatic License Plate Recognition (ALPR) system with vehicle detection, built with Python, FastAPI, ONNX Runtime, and modern DevOps practices.

## 🚀 Key Features

### Core Functionality
- **License Plate Detection**: High-accuracy detection and OCR for license plates
- **Vehicle Classification**: Identifies multiple vehicle types (car, truck, bus, bike, auto)
- **Real-time Processing**: Efficient processing of images and video streams
- **RESTful API**: Comprehensive API documentation with Swagger UI

### Security & Authentication
- 🔐 JWT-based authentication
- 🔑 Role-based access control
- 🔒 Secure password hashing with bcrypt

### Monitoring & Observability
- 📊 **Grafana Dashboards**: Real-time system metrics and visualizations
- 🔔 **Alerting**: Proactive notifications for system issues
- 📈 **Prometheus**: Time-series metrics collection
- 📝 **Loki**: Centralized logging

### Deployment & Operations
- 🐳 **Docker & Docker Compose**: Containerized deployment
- 🔄 **CI/CD**: GitHub Actions for automated testing and deployment
- 🔄 **Auto-scaling**: Designed for horizontal scaling
- 🔄 **Zero-downtime deployments**: Rolling updates for high availability

### Data Management
- 💾 **Database**: PostgreSQL (production) / SQLite (development)
- 📂 **File Storage**: Persistent storage for uploads and results
- 🔄 **Backups**: Automated database backups with verification

### Security & Compliance
- 🔒 **TLS/SSL**: Secure communication with Let's Encrypt
- 🔐 **Firewall**: UFW-based network security
- 🔄 **Automatic Updates**: Security patches and updates

## 🚀 Quick Start

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+
- Python 3.9+
- NVIDIA Docker (for GPU acceleration)

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/alpr-system.git
   cd alpr-system
   ```

2. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start the stack**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Web UI: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Grafana: http://localhost:3000 (admin/admin)
   - Prometheus: http://localhost:9090

## 🛠 System Architecture

### Core Components
- **ALPR Engine**: ONNX-based license plate and vehicle detection
- **API Layer**: FastAPI for high-performance request handling
- **Database**: PostgreSQL for production, SQLite for development
- **Cache**: Redis for session management and rate limiting
- **Storage**: Persistent volumes for uploads and results

### Monitoring Stack
- **Prometheus**: Metrics collection and alerting
- **Grafana**: Visualization and dashboards
- **Loki**: Log aggregation
- **Promtail**: Log collection

## 🔧 Configuration

### Environment Variables
Key configuration options in `.env`:
```ini
# Application
DEBUG=False
SECRET_KEY=your-secret-key

# Database
POSTGRES_USER=alpr
POSTGRES_PASSWORD=secure-password
POSTGRES_DB=alpr_db

# Monitoring
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=admin

# SSL (for production)
DOMAIN=your-domain.com
EMAIL=admin@your-domain.com
```

## 🛡️ Security

### Firewall Configuration
```bash
# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable
```

### SSL Certificate
```bash
# Run the Let's Encrypt setup
./nginx/init-letsencrypt.sh
```

## 📊 Monitoring & Alerts

### Key Metrics Monitored
- API request rates and error rates
- System resource usage (CPU, memory, disk)
- ALPR detection accuracy and confidence
- Database performance metrics

### Alerting Rules
- High error rates (>2% 5xx responses)
- High API latency (>500ms p95)
- Service availability
- Resource constraints (CPU, memory, disk)
- ALPR-specific metrics

## 🔄 Backup & Recovery

### Automated Backups
```bash
# Run backup verification
./scripts/verify-backup.sh

# View backup logs
cat db_backup/verification.log
```

### Backup Schedule
```cron
# Daily backup at 2 AM
0 2 * * * /path/to/backup/backup-db.sh
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
   - [x] Add health checks and monitoring

5. **Documentation**
   - [x] Write comprehensive README
   - [x] Add API documentation
   - [x] Include setup and usage guides
   - [x] Add contribution guidelines

## 📋 Prerequisites

- Python 3.8+
- Docker and Docker Compose (for containerized deployment)
- CUDA (optional, for GPU acceleration)

## Installation

### Local Development

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd alpr-system
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements-updated.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

5. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

### Docker Deployment

1. Build and start the containers:
   ```bash
   docker-compose up --build
   ```

2. The application will be available at `http://localhost:8000`

## API Documentation

Once the application is running, you can access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Usage

### Web Interface

1. Open `http://localhost:8000` in your browser
2. Use the web interface to upload images or videos for processing

### API Endpoints

- `POST /api/v1/process-image/` - Process an image
- `POST /api/v1/process-video/` - Process a video
- `GET /api/v1/detections/` - List all detections
- `GET /api/v1/detections/{id}` - Get detection details
- `GET /api/v1/stats/` - Get statistics

## Configuration

Edit the `.env` file to configure the application:

```ini
# Application
DEBUG=True
SECRET_KEY=your-secret-key

# Database
DATABASE_URL=sqlite:///./alpr.db

# Model
USE_GPU=False
MODEL_PATH=best_ALPR_SET3_nosimp.onnx

# File storage
UPLOAD_FOLDER=static/uploads
RESULT_FOLDER=static/results
```

## 🚀 Getting Started

### Quick Start with Docker

```bash
# Clone the repository
git clone <repository-url>
cd alpr-system

# Start the application
docker-compose up --build
```

### Local Development Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements-updated.txt
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

4. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

## 🧪 Testing

Run the test suite:
```bash
pytest
```

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ✨ Acknowledgments

- [ONNX Runtime](https://onnxruntime.ai/) for efficient model inference
- [FastAPI](https://fastapi.tiangolo.com/) for the high-performance web framework
- [OpenCV](https://opencv.org/) for computer vision capabilities
- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) for optional OCR functionality

- [ONNX Runtime](https://onnxruntime.ai/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [OpenCV](https://opencv.org/)

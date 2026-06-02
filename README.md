# 🚀 QA Automation Framework - iM-PROVE Platform

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org)
[![Playwright](https://img.shields.io/badge/Playwright-1.40.0-green)](https://playwright.dev)
[![Pytest](https://img.shields.io/badge/Pytest-7.4.3-red)](https://pytest.org)
[![AWS](https://img.shields.io/badge/AWS-Fargate-orange)](https://aws.amazon.com/fargate/)

## 👨‍💻 About Me

**QA Automation Engineer** specializing in test automation frameworks for web platforms. Experienced in designing scalable automation solutions using industry best practices like Page Object Model, CI/CD integration, and cloud deployment on AWS.

---

## 🎯 Project Overview

Enterprise-grade test automation framework for the iM-PROVE educational platform. This framework validates critical user journeys across multiple user roles (teachers, students, administrators) in QA environments with comprehensive reporting and evidence collection.

### Key Features

- **Multi-Role Testing**: Automated tests for teachers, students, and backoffice users
- **Session Management**: Smart authentication handling with headless execution support
- **Comprehensive Reporting**: HTML reports with embedded screenshots and PDF generation
- **Cloud Integration**: AWS Fargate deployment with S3 evidence storage
- **CI/CD Ready**: Bitbucket Pipelines configuration for automated execution
- **Smart Waits**: Dynamic wait strategies for stable test execution
- **Error Handling**: Robust error recovery and orphan process cleanup

---

## 🛠️ Tech Stack

| Technology | Purpose | Version |
|------------|---------|---------|
| **Python** | Core language | 3.9+ |
| **Playwright** | Browser automation | 1.40.0 |
| **Pytest** | Test framework | 7.4.3 |
| **Page Object Model** | Design pattern | - |
| **AWS Fargate** | Cloud execution | - |
| **AWS S3** | Evidence storage | - |
| **Docker** | Containerization | - |
| **Bitbucket Pipelines** | CI/CD | - |

---

## 📊 Test Coverage

### Implemented Test Suites

- **IMPR-1057**: Teacher role - Academic Reports and Evaluation Grids
- **IMPR-1133**: Student role - Complete matrix validation
- **Backoffice Tests**: Section management and administrative functions
- **Smoke Tests**: Critical path validation
- **Production Tests**: Live environment monitoring
- **Multi-Calendar Tests**: Cross-year validation

### Test Architecture

```
tests/
├── test_matriz_profesor_completa.py    # Teacher workflows
├── test_matriz_alumno_completa.py      # Student workflows
├── test_backoffice_secciones_completo.py  # Admin workflows
├── test_smoke_test_definitivo.py       # Critical paths
├── test_produccion.py                  # Production monitoring
└── test_qa_verificacion.py             # QA environment validation
```

---

## 🏗️ Architecture

### Design Patterns

- **Page Object Model**: Clean separation between test logic and page interactions
- **Factory Pattern**: Dynamic page object creation
- **Strategy Pattern**: Multiple wait strategies for different scenarios
- **Builder Pattern**: Flexible test data generation with Faker

### Project Structure

```
improve-automation/
├── pages/              # Page Objects (POM implementation)
│   ├── base_page.py          # Base page with common methods
│   ├── login_page.py         # Authentication flows
│   ├── reports_page.py       # Report interactions
│   ├── menu_page.py          # Navigation elements
│   └── backoffice_page.py    # Admin functions
├── tests/              # Test suites organized by user role
├── config/             # Configuration management
│   └── settings.py           # URLs, credentials, environment settings
├── utils/              # Helper utilities
│   ├── screenshot_helper.py  # Evidence capture
│   ├── calendar_helper.py    # Date/time handling
│   ├── smart_waits.py        # Dynamic wait strategies
│   ├── s3_uploader.py        # Cloud storage integration
│   └── error_handler.py      # Error recovery
├── scripts/            # Execution scripts
│   ├── setup_session.py      # Session generation
│   └── ejecutar_*.sh         # Test execution scripts
├── aws/                # AWS infrastructure
│   ├── ecs-task-definition.json
│   └── setup-fargate.sh
├── docs/               # Comprehensive documentation
└── evidencias/         # Test evidence (gitignored)
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Docker (for containerized execution)
- AWS CLI (for cloud deployment)

### Installation

```bash
# Clone repository
git clone <repository-url>
cd improve-automation

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
playwright install

# Configure environment
cp .env.example .env
# Edit .env with your credentials
```

### Running Tests

```bash
# Quick start (recommended for first run)
./RUN_ME_FIRST.sh

# Run specific test suite
./scripts/ejecutar_IMPR-1057.sh

# Run with pytest directly
pytest tests/test_matriz_profesor_completa.py -v --html=reports/report.html

# Run in parallel
pytest tests/ -n auto --dist loadscope
```

---

## ☁️ Cloud Deployment

### AWS Fargate Setup

The framework is designed for cloud execution on AWS Fargate:

```bash
# Deploy to AWS Fargate
cd aws
./setup-fargate.sh
```

**Features:**
- Containerized test execution
- Automatic scaling
- S3 integration for evidence storage
- Secrets Manager for credential management
- CloudWatch logging

### CI/CD Integration

Bitbucket Pipelines configuration included:
- Automated test execution on push
- Parallel test execution
- Artifact generation and storage
- Notification integration (Slack/Google Chat)

---

## 📈 Best Practices Implemented

### Test Stability
- **Smart Waits**: Dynamic wait strategies instead of fixed sleeps
- **Network Idle Detection**: Waits for network completion before actions
- **Element Visibility Checks**: Robust element interaction
- **Orphan Process Cleanup**: Automatic cleanup of hanging processes

### Code Quality
- **PEP 8 Compliance**: Clean, readable code
- **Type Hints**: Better code documentation
- **Comprehensive Logging**: Detailed execution traces
- **Error Recovery**: Graceful failure handling

### Security
- **Environment Variables**: Sensitive data in .env files
- **Secrets Management**: AWS Secrets Manager integration
- **Gitignore Best Practices**: No credentials in repository
- **Session Isolation**: Separate session management per test

---

## 📚 Documentation

- **[Project Guide](docs/GUIA_PROYECTO.md)**: Complete project documentation and usage guide
- **[AWS Deployment Guide](GUIA_DESPLIEGUE_FARGATE.md)**: Cloud deployment instructions for AWS Fargate
- **[Architecture Overview](ARQUITECTURA_AWS_FARGATE.md)**: System architecture and infrastructure design

---

## 🎓 Skills Demonstrated

- **Test Automation**: End-to-end test automation with Playwright
- **Framework Design**: Scalable, maintainable test architecture
- **Cloud Computing**: AWS services (Fargate, S3, Secrets Manager)
- **CI/CD**: Pipeline configuration and automation
- **DevOps**: Containerization with Docker
- **Best Practices**: POM, design patterns, code quality
- **Problem Solving**: Complex test scenario handling
- **Documentation**: Comprehensive technical documentation

---

## 📞 Contact

- **LinkedIn**: [linkedin.com/in/cfct95](https://linkedin.com/in/cfct95)
- **Email**: cristianct09@gmail.com
- **Phone**: +57 333 275 5711

---

**Last Updated**: June 2026  
**Framework Version**: 2.0  
**Status**: Production Ready

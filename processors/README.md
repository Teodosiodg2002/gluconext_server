# CARP Data Processors

Microservices for data processing and analysis within the CARP platform.

## Overview

Repository containing multiple data processing microservices for the CARP ecosystem:

- **glucose-processor**: Processes continuous glucose monitoring (CGM) data and generates predictions
- **future processors**: Activity processor, heart rate processor, etc.

## Project Structure

```
carp-data-processors/
├── glucose-processor/       # Glucose processing service
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── shared/                  # Shared utilities and base classes
│   └── __init__.py
└── README.md
```

## Requirements

- Python 3.11+
- PostgreSQL (via Docker)
- RabbitMQ (via Docker)

## Development Setup

### Glucose Processor

```bash
cd glucose-processor

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export PROFILE=local
export DB_HOST=localhost
export DB_NAME=carp_predictions
export DB_USER=admin
export DB_PASSWORD=password
export RABBIT_HOST=localhost
export RABBIT_USER=admin
export RABBIT_PASSWORD=password

# Run the service
python main.py
```

## Docker Build

```bash
# Glucose processor
docker build -t carp-glucose-processor:latest ./glucose-processor
```

## Environment Variables

All processors use the same environment variables:

- `PROFILE`: Environment profile (local, development, staging, production)
- `DB_HOST`: PostgreSQL host
- `DB_NAME`: Database name (processor-specific)
- `DB_USER`: Database username
- `DB_PASSWORD`: Database password
- `RABBIT_HOST`: RabbitMQ host
- `RABBIT_USER`: RabbitMQ username
- `RABBIT_PASSWORD`: RabbitMQ password


## Adding a New Processor

1. Create a new directory for the processor:
   ```bash
   mkdir my-processor
   cd my-processor
   ```

2. Create standard files:
   - `main.py` - Main application entry point
   - `requirements.txt` - Python dependencies
   - `Dockerfile` - Docker image definition

3. Use the `shared` module utilities for common functionality

4. Update `carp-infrastructure/docker-compose.yml` with the new service. Para cada nuevo procesador:
4.1	Crear init-<nombre>.sql con la tabla y hypertable correspondiente
4.2	Añadir servicio timescaledb-<nombre> en docker-compose
4.3	Añadir volumen timescaledb-<nombre>
4.4	Crear el procesador con DB_HOST=carp-timescaledb-<nombre>-${PROFILE} y DB_NAME=<nombre>

## License


See LICENSE file in the root directory

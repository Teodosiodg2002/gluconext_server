# CARP Infrastructure

Docker Compose orchestration for the CARP (Continuous Activity Recognition and Personalization) project.

## Overview

This repository manages the complete infrastructure for the CARP ecosystem, including:

- **carp-webservices-spring**: Main backend service (Spring/Kotlin)
- **carp-mirroring-service**: Data mirroring microservice (Python)
- **carp-glucose-processor**: Glucose data processing microservice (Python)
- **Supporting services**: PostgreSQL, RabbitMQ, Keycloak, Prometheus, Grafana, Mailhog

## Project Structure

```
carp-infrastructure/
├── docker-compose.yml        # Docker Compose configuration
├── deployment.sh             # Deployment script
├── .env.example             # Environment variables template
├── deployment/              # Configuration files
│   ├── postgres/           # PostgreSQL init scripts
│   ├── rabbitmq/           # RabbitMQ configuration
│   ├── keycloak/           # Keycloak realm and themes
│   └── monitoring/         # Prometheus and Grafana configs
└── README.md
```

## Prerequisites

- Docker and Docker Compose
- Docker socket access (`/var/run/docker.sock`)
- All three CARP service repositories cloned in the parent directory:
  - `../carp-webservices-spring/`
  - `../carp-mirroring-service/`
  - `../carp-glucose-processor/`

## Setup

### 1. Clone all repositories

```bash
cd ~/proyectos
git clone <webservices-repo> carp-webservices-spring
git clone <mirroring-repo> carp-mirroring-service
git clone <glucose-repo> carp-glucose-processor
git clone <infrastructure-repo> carp-infrastructure
```

### 2. Configure environment

```bash
cd carp-infrastructure
cp .env.example .env
# Edit .env with your configuration
```

### 3. Deploy

```bash
./deployment.sh
```

## Configuration

Edit `.env` to configure:

```env
PROFILE=local              # Environment: local, development, staging, production
ADMIN_USER=admin          # Admin username
ADMIN_PASSWORD=changeme   # Admin password
CAWS_PORT=8080           # CARP WebServices port
KC_PORT=8080             # Keycloak port
PROMETHEUS_PORT=9090     # Prometheus port
GRAFANA_PORT=3000        # Grafana port
```

## Available Profiles

- **local**: Development environment with all services (includes mirroring-test and glucose-processor)
- **development**: Development environment with full stack
- **staging**: Staging environment
- **production**: Production environment

## Usage

### Deploy with profile

```bash
PROFILE=local ./deployment.sh
```

### Force rebuild (remove and restart)

```bash
./deployment.sh -r
```

### Access Services

- **CARP WebServices**: http://localhost:8080
- **Keycloak**: http://localhost:8080/auth
- **Mailhog**: http://localhost:8025 (SMTP testing)
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000
- **RabbitMQ Management**: http://localhost:15672
- **PostgreSQL**: localhost:5432

## Database Access

- **Host**: localhost (from host machine)
- **Port**: 5432
- **User**: admin (default)
- **Password**: From `.env` ADMIN_PASSWORD
- **Databases**:
  - `carp`: Main application database
  - `keycloak`: Identity management
  - `carp_predictions`: Glucose predictions

## Volumes

Named Docker volumes are created for persistent data:

- `rabbitmq-<PROFILE>`
- `postgres-<PROFILE>`
- `keycloak-<PROFILE>`
- `prometheus-<PROFILE>`

## Troubleshooting

### Docker socket not found

Ensure Docker socket is mounted when running in container:

```bash
docker run -v /var/run/docker.sock:/var/run/docker.sock ...
```

### Services not communicating

Check that the Docker network `carp-<PROFILE>` exists:

```bash
docker network ls | grep carp
```

### Database initialization issues

If PostgreSQL init fails, reset with:

```bash
docker volume rm postgres-<PROFILE>
./deployment.sh -r
```

## Development Workflow

### Local development with hot reload

```bash
PROFILE=local ./deployment.sh
```

The `mirroring-test` and `glucose-processor` services will mount source code volumes for live development.

### View logs

```bash
docker compose -p "carp-webservices-<PROFILE>" logs -f <service-name>
```

### Access database

```bash
docker exec -it carp-postgres-<PROFILE> psql -U admin -d carp
```

## Next Steps

1. Create repositories for the Python microservices:
   - `carp-mirroring-service`
   - `carp-glucose-processor`

2. Update `docker-compose.yml` service build contexts once repositories are set up

3. Configure environment-specific `.env` files for each profile

## License

See LICENSE file in the root directory

## Support

For issues and questions, refer to the individual service repositories

#!/usr/bin/env bash
set -euo pipefail

error()
{
    echo "Error:" "$@" 1>&2
}

# If Docker socket is not mounted
if [[ ! -S /var/run/docker.sock ]] ; then
    error "Please bind mount in the docker socket to /var/run/docker.sock"
    error "docker run -v /var/run/docker.sock:/var/run/docker.sock"
    error "...or make sure you have access to the docker socket at /var/run/docker.sock"
      exit 1
fi

ENV=".env"
source ".env"

STACK_NAME="gluconext-${PROFILE}"
COMPOSE_BASE=(docker compose --profile "${PROFILE}" -p "${STACK_NAME}")
COMPOSE_SWARM=(docker compose -f docker-compose.yml -f docker-compose.swarm.yml --profile "${PROFILE}" -p "${STACK_NAME}")

remove_container_and_untag_image() {
  local NAME=$1
  local IMAGE=$2

  echo "Removing the container $NAME (if it exists)..."
  docker container stop "$NAME" >/dev/null 2>&1 || true
  docker container rm "$NAME" >/dev/null 2>&1 || true
  echo "Untagging the image $IMAGE..."
  docker image rm "$IMAGE" >/dev/null 2>&1 || true
}

wait_for_stack_removal() {
  local stack=$1
  local attempts=0
  while docker stack ls --format '{{.Name}}' | grep -qx "$stack"; do
    if (( attempts >= 60 )); then
      error "Timeout esperando a que el stack $stack se elimine"
      exit 1
    fi
    sleep 2
    attempts=$((attempts + 1))
  done
}

ensure_swarm() {
  local state
  state="$(docker info --format '{{.Swarm.LocalNodeState}}' 2>/dev/null || echo inactive)"
  if [[ "$state" != "active" ]]; then
    echo "Inicializando Docker Swarm (nodo único)..."
    docker swarm init --advertise-addr 127.0.0.1 2>/dev/null || docker swarm init
  fi
}

# Check flags
REMOVE=false
SWARM=false

while getopts ":rs" opt; do
    case ${opt} in
        r)
            REMOVE=true
            ;;
        s)
            SWARM=true
            ;;
        \?)
            echo "Invalid option: $OPTARG" 1>&2
            echo "Uso: $0 [-r] [-s]   (-r elimina, -s despliega en Swarm)" 1>&2
            exit 1
            ;;
    esac
done
shift $((OPTIND -1))

# Create volumes used by the profile
VOLUMES=("rabbitmq" "postgres" "keycloak" "prometheus" "timescaledb-glucose" "timescaledb-step" "timescaledb-glucose-rounded" "timescaledb-glucose-mean-analytics" "timescaledb-glucose-weight-linear-analytics" "timescaledb-glucose-trend-analytics" "recommendation-postgres" "mirroring" "patient-doctor-postgres")
for volume in "${VOLUMES[@]}"
do
  docker volume create --name "${volume}"-"${PROFILE}" >/dev/null 2>&1 || true
done

# Create the network for the profile
NETWORK="carp-${PROFILE}"
if [[ "$SWARM" == true ]]; then
  ensure_swarm
  if ! docker network inspect "${NETWORK}" >/dev/null 2>&1; then
    docker network create --driver overlay --attachable "${NETWORK}"
  fi
else
  docker network inspect "${NETWORK}" >/dev/null 2>&1 || docker network create --driver bridge "${NETWORK}"
fi

# Prepare database script
# https://unix.stackexchange.com/questions/112023/how-can-i-replace-a-string-in-a-files/112024#112024
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
  sed -i "s/    OWNER = .*/    OWNER = ${ADMIN_USER}/g" ./deployment/postgres/init.sql || exit 1
elif [[ "$OSTYPE" == "darwin"* ]]; then
  sed -i "" "s/    OWNER = .*/    OWNER = ${ADMIN_USER}/g" ./deployment/postgres/init.sql || exit 1
fi

if [ "$REMOVE" = true ]; then
  if [[ "$SWARM" == true ]]; then
    echo "Eliminando stack Swarm ${STACK_NAME}..."
    docker stack rm "${STACK_NAME}" >/dev/null 2>&1 || true
    wait_for_stack_removal "${STACK_NAME}"
  else
    # Elimina contenedores e imágenes construidas por este compose.
    remove_container_and_untag_image "gluconext-carp-webservices-${PROFILE}" "gluconext-carp-webservices:${PROFILE}"
    remove_container_and_untag_image "gluconext-carp-mirroring-${PROFILE}" "gluconext-carp-mirroring:${PROFILE}"
    remove_container_and_untag_image "gluconext-carp-portal-${PROFILE}" "gluconext-carp-portal:${PROFILE}"
    remove_container_and_untag_image "gluconext-glucose-processor-${PROFILE}" "gluconext-glucose-processor:${PROFILE}"
    remove_container_and_untag_image "gluconext-glucose-rounded-processor-${PROFILE}" "gluconext-glucose-rounded-processor:${PROFILE}"
    remove_container_and_untag_image "gluconext-step-processor-${PROFILE}" "gluconext-step-processor:${PROFILE}"
    remove_container_and_untag_image "gluconext-doctor-web-app-bff-${PROFILE}" "gluconext-doctor-web-app-bff:${PROFILE}"
    remove_container_and_untag_image "gluconext-patient-mobile-app-bff-${PROFILE}" "gluconext-patient-mobile-app-bff:${PROFILE}"
    remove_container_and_untag_image "gluconext-webapp-${PROFILE}" "gluconext-webapp:${PROFILE}"
    remove_container_and_untag_image "gluconext-data-api-composer-${PROFILE}" "gluconext-data-api-composer:${PROFILE}"
    remove_container_and_untag_image "gluconext-analytics-api-composer-${PROFILE}" "gluconext-analytics-api-composer:${PROFILE}"
    remove_container_and_untag_image "gluconext-patient-doctor-${PROFILE}" "gluconext-patient-doctor:${PROFILE}"
    remove_container_and_untag_image "gluconext-glucose-mean-analytics-${PROFILE}" "gluconext-glucose-mean-analytics:${PROFILE}"
    remove_container_and_untag_image "gluconext-glucose-weight-linear-analytics-${PROFILE}" "gluconext-glucose-weight-linear-analytics:${PROFILE}"
    remove_container_and_untag_image "gluconext-glucose-trend-analytics-${PROFILE}" "gluconext-glucose-trend-analytics:${PROFILE}"
    remove_container_and_untag_image "gluconext-recommendation-${PROFILE}" "gluconext-recommendation:${PROFILE}"

    "${COMPOSE_BASE[@]}" down
  fi
fi

if [[ "$SWARM" == true ]]; then
  STACK_JSON="/tmp/gluconext-stack-${PROFILE}.json"
  echo "Construyendo imágenes para Swarm..."
  "${COMPOSE_SWARM[@]}" build
  echo "Generando manifiesto del stack..."
  "${COMPOSE_SWARM[@]}" config --format json > "${STACK_JSON}.raw"
  python3 ./scripts/sanitize-stack-compose.py "${STACK_JSON}.raw" "${STACK_JSON}"
  echo "Desplegando stack ${STACK_NAME}..."
  docker stack deploy -c "${STACK_JSON}" "${STACK_NAME}"
  echo "Stack desplegado. Estado:"
  docker stack services "${STACK_NAME}"
else
  # Modo Compose clásico (desarrollo local, sin réplicas)
  "${COMPOSE_BASE[@]}" up -d
fi

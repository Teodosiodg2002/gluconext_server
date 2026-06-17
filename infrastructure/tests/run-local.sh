#!/usr/bin/env bash
# Pruebas de carga en local contra el stack docker compose (perfil local).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "${ROOT}/.." && pwd)"

# Carga credenciales del stack local si existen.
if [[ -f "${REPO}/infrastructure/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "${REPO}/infrastructure/.env"
  set +a
  export RABBIT_USER="${ADMIN_USER:-admin}"
  export RABBIT_PASSWORD="${ADMIN_PASSWORD:-admin}"
fi
# Desde el host, RabbitMQ está publicado en localhost (no el hostname Docker).
export RABBIT_HOST="${RABBIT_HOST:-localhost}"
if [[ "${RABBIT_HOST}" == "rabbitmq" ]]; then
  export RABBIT_HOST=localhost
fi
NETWORK="${DOCKER_NETWORK:-carp-local}"
K6_IMAGE="${K6_IMAGE:-grafana/k6:latest}"
# UUIDs válidos para TimescaleDB; ver amqp/load_test_ids.py
export LOAD_PATIENT_ID="${LOAD_PATIENT_ID:-7fb62d05-0467-5972-801b-3816bc798cd0}"
export LOAD_STUDY_ID="${LOAD_STUDY_ID:-22222222-2222-4222-8222-222222222222}"

usage() {
  cat <<'EOF'
Uso: ./run-local.sh <comando>

Comandos:
  seed          Publica 20 mensajes de glucosa en RabbitMQ (semilla)
  ingest        Carga AMQP sostenida (RATE=50 DURATION=60 por defecto)
  smoke         k6 smoke: 5 VUs, 30s → compositores
  load          k6 rampa: hasta 50 VUs → compositores
  stress        k6 estrés: hasta 200 VUs, 8 min
  combined      ingesta AMQP + load en paralelo (LT-04)
  hammer        ingesta 100 msg/s + stress HTTP (el más duro)
  hammer-light  ingesta 100 msg/s + stress HTTP reducido (mismos endpoints, máx. 50 VU)
  all           seed + espera + smoke

Variables de entorno opcionales:
  DOCKER_NETWORK   red Docker (default: carp-local)
  RABBIT_HOST      host RabbitMQ (default: localhost)
  RATE, DURATION   para ingest (hammer y hammer-light: 100 msg/s, 480 s por defecto)
  LOAD_PATIENT_ID, LOAD_STUDY_ID  UUIDs de prueba (ver amqp/load_test_ids.py)
EOF
}

require_network() {
  if ! docker network inspect "${NETWORK}" >/dev/null 2>&1; then
    echo "Red Docker '${NETWORK}' no existe. Levanta el stack:"
    echo "  cd infrastructure && ./deployment.sh"
    exit 1
  fi
}

run_k6() {
  local script="$1"
  require_network
  docker run --rm -i \
    --network "${NETWORK}" \
    -v "${ROOT}/k6:/scripts" \
    -e DATA_API_URL="${DATA_API_URL:-http://data-api-composer:6010}" \
    -e ANALYTICS_API_URL="${ANALYTICS_API_URL:-http://analytics-api-composer:6020}" \
    -e LOAD_PATIENT_ID="${LOAD_PATIENT_ID}" \
    -e LOAD_STUDY_ID="${LOAD_STUDY_ID}" \
    "${K6_IMAGE}" run "/scripts/${script}"
}

run_seed() {
  local venv="${ROOT}/amqp/.venv"
  if [[ ! -d "${venv}" ]]; then
    python3 -m venv "${venv}"
    "${venv}/bin/pip" install -q -r "${ROOT}/amqp/requirements.txt"
  fi
  "${venv}/bin/python" "${ROOT}/amqp/seed_glucose.py" \
    --host "${RABBIT_HOST:-localhost}" \
    --user "${RABBIT_USER:-admin}" \
    --password "${RABBIT_PASSWORD:-admin}" \
    --count "${SEED_COUNT:-20}"
}

run_ingest() {
  local venv="${ROOT}/amqp/.venv"
  if [[ ! -d "${venv}" ]]; then
    python3 -m venv "${venv}"
    "${venv}/bin/pip" install -q -r "${ROOT}/amqp/requirements.txt"
  fi
  "${venv}/bin/python" "${ROOT}/amqp/glucose_ingest_load.py" \
    --host "${RABBIT_HOST:-localhost}" \
    --user "${RABBIT_USER:-admin}" \
    --password "${RABBIT_PASSWORD:-admin}" \
    --rate "${RATE:-50}" \
    --duration "${DURATION:-60}"
}

cmd="${1:-}"
case "${cmd}" in
  seed)
    run_seed
    ;;
  ingest)
    run_ingest
    ;;
  smoke)
    run_k6 compositors-smoke.js
    ;;
  load)
    run_k6 compositors-load.js
    ;;
  stress)
    run_k6 compositors-stress.js
    ;;
  combined)
    RATE="${RATE:-50}" DURATION="${DURATION:-240}" run_ingest &
    ingest_pid=$!
    trap 'kill "${ingest_pid}" 2>/dev/null || true' EXIT
    echo "Ingesta en background (PID ${ingest_pid}). Consultas en 10 s..."
    sleep 10
    run_k6 compositors-load.js
    wait "${ingest_pid}" || true
  ;;
  hammer)
    RATE="${RATE:-100}" DURATION="${DURATION:-480}" run_ingest &
    ingest_pid=$!
    trap 'kill "${ingest_pid}" 2>/dev/null || true' EXIT
    echo "Ingesta ${RATE} msg/s en background (PID ${ingest_pid}). Estrés HTTP en 10 s..."
    sleep 10
    run_k6 compositors-stress.js
    wait "${ingest_pid}" || true
    ;;
  hammer-light)
    RATE="${RATE:-100}" DURATION="${DURATION:-480}" run_ingest &
    ingest_pid=$!
    trap 'kill "${ingest_pid}" 2>/dev/null || true' EXIT
    echo "Ingesta ${RATE} msg/s (PID ${ingest_pid}). Stress HTTP reducido en 10 s..."
    sleep 10
    run_k6 compositors-hammer-light.js
    wait "${ingest_pid}" || true
    ;;
  all)
    run_seed
    echo "Esperando propagación del pipeline (15s)..."
    sleep 15
    run_k6 compositors-smoke.js
    ;;
  -h|--help|help|"")
    usage
    ;;
  *)
    echo "Comando desconocido: ${cmd}"
    usage
    exit 1
    ;;
esac

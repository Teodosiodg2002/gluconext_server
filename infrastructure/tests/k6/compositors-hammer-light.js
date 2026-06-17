import http from 'k6/http';
import { check, sleep } from 'k6';
import { dataQueryBody, analyticsQueryBody, jsonHeaders } from './lib/payloads.js';

const DATA_URL = __ENV.DATA_API_URL || 'http://data-api-composer:6010';
const ANALYTICS_URL = __ENV.ANALYTICS_API_URL || 'http://analytics-api-composer:6020';

// Misma forma que compositors-stress.js, ~4× menos VUs y el doble de pausa entre iteraciones.
export const options = {
  scenarios: {
    stress: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '2m', target: 12 },
        { duration: '3m', target: 38 },
        { duration: '2m', target: 50 },
        { duration: '1m', target: 0 },
      ],
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(95)<3000'],
  },
};

export default function () {
  const dataRes = http.post(`${DATA_URL}/api/data-queries`, dataQueryBody(), {
    headers: jsonHeaders,
    tags: { name: 'data-queries' },
  });
  check(dataRes, { 'data 200': (r) => r.status === 200 });

  const analyticsRes = http.post(
    `${ANALYTICS_URL}/api/analytics-queries`,
    analyticsQueryBody(),
    { headers: jsonHeaders, tags: { name: 'analytics-queries' } },
  );
  check(analyticsRes, { 'analytics 200': (r) => r.status === 200 });

  sleep(1);
}

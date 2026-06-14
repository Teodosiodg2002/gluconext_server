import http from 'k6/http';
import { check, sleep } from 'k6';
import { dataQueryBody, analyticsQueryBody, jsonHeaders } from './lib/payloads.js';

const DATA_URL = __ENV.DATA_API_URL || 'http://data-api-composer:6010';
const ANALYTICS_URL = __ENV.ANALYTICS_API_URL || 'http://analytics-api-composer:6020';

export const options = {
  scenarios: {
    doctors_querying: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '1m', target: 25 },
        { duration: '2m', target: 50 },
        { duration: '1m', target: 0 },
      ],
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.02'],
    'http_req_duration{name:data-queries}': ['p(95)<1500'],
    'http_req_duration{name:analytics-queries}': ['p(95)<2000'],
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

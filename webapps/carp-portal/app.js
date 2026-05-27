require('dotenv').config()
const express = require('express');
const proxy = require('express-http-proxy');
const history = require('connect-history-api-fallback');
const path = require('path');
const helmet = require('helmet');

const port = process.env.VITE_PORT || process.env.PORT || 3000;
const app = express();

// hide info telling it is an express app, to avoid express-specified attack
app.disable('x-powered-by');

// set up HTTP headers properly (must be before other middleware)
app.use(helmet());

app.use(express.json())
app.use(express.urlencoded())

// Proxy configuration for backend API
// In Docker: set BACKEND_URL=http://carp-ws:${CAWS_PORT} in docker-compose
// Locally: backend runs on CAWS_PORT (e.g. 8087); use same port in BACKEND_URL or Vite proxy target
const backendUrl = process.env.BACKEND_URL || process.env.VITE_BACKEND_URL || 'http://localhost:8087';
app.use('/proxy', proxy(backendUrl, {
  proxyReqPathResolver: (req) => {
    // Remove /proxy prefix and forward the rest
    return req.url.replace(/^\/proxy/, '');
  },
  proxyReqOptDecorator: (proxyReqOpts, srcReq) => {
    // Add headers similar to Vite proxy
    proxyReqOpts.headers = proxyReqOpts.headers || {};
    proxyReqOpts.headers['ngrok-skip-browser-warning'] = '69420';
    return proxyReqOpts;
  },
}));

const bffUrl = process.env.BFF_URL || 'http://localhost:5200';
app.use('/bff', proxy(bffUrl, {
  proxyReqPathResolver: (req) => req.url.replace(/^\/bff/, ''),
}));

// enable history, always rewire to index.html
app.use(history({
  verbose: true
}))

// specify directory of the static webpages (bundle.js, index.html)
const staticPath = path.join(__dirname, 'build')
app.use(express.static(staticPath));

// start http application
app.listen(port, '0.0.0.0', function onStart(err) {
  if (err) {
    console.log(err);
  }
  console.info('==> 🌎 Listening on port %s. Open up http://0.0.0.0:%s/ in your browser.', port, port);
});

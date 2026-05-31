FROM node:22-alpine AS builder
RUN apk add --no-cache rsync python3 make g++
WORKDIR /app

ARG VITE_BFF_BASE_URL=/bff
ENV VITE_BFF_BASE_URL=$VITE_BFF_BASE_URL

COPY package.json ./
COPY non_npm_dependencies ./non_npm_dependencies/

RUN npm install --legacy-peer-deps

COPY . .
RUN npm run build

FROM node:22-alpine AS production
RUN mkdir -p /home/node/app && chown -R node:node /home/node/app
WORKDIR /home/node/app

COPY package.server.json ./package.json
RUN npm install --omit=dev && npm cache clean --force

COPY --from=builder --chown=node:node /app/build ./build/
COPY --chown=node:node app.js ./

USER node
ENV VITE_PORT=3000
EXPOSE 3000
CMD ["node", "app.js"]

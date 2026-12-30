FROM node:22-slim

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts

COPY src ./src
COPY LICENSE README.md ./

RUN mkdir -p /cache /data && chown -R node:node /cache /data /app

ENV NODE_ENV=production
ENV YAP_MCP_CACHE=/cache

USER node

ENTRYPOINT ["node", "src/index.js"]

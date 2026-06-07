# Build from the REPO ROOT context so the workspace libs are available:
#   docker build -f packages/server/Dockerfile -t videonim-server .
# The libs (@videonim/x-url, @videonim/contracts) are bundled into the server
# output by tsup, so the runtime image installs only the server's prod deps.

# Base-image registry prefix (include a trailing slash). Empty default → public
# Docker Hub, so `docker build` works for anyone. CI / Fly users route base
# images through their registry:  --build-arg REGISTRY=<host>/docker/
ARG REGISTRY=

# --- build stage: install the workspace and compile ---
FROM ${REGISTRY}node:24-slim AS build
WORKDIR /repo
# Manifests first (better layer caching). All workspace package.jsons are needed
# for `npm ci` to resolve the workspace from the root lockfile.
COPY package.json package-lock.json ./
COPY packages/x-url/package.json packages/x-url/package.json
COPY packages/contracts/package.json packages/contracts/package.json
COPY packages/server/package.json packages/server/package.json
COPY packages/web/package.json packages/web/package.json
RUN npm ci
# Sources for the libs + server, then build libs first (server bundles them).
COPY packages/x-url packages/x-url
COPY packages/contracts packages/contracts
COPY packages/server packages/server
RUN npm run build -w @videonim/x-url \
 && npm run build -w @videonim/contracts \
 && npm run build -w @videonim/server

# --- runtime stage: production deps only, non-root ---
FROM ${REGISTRY}node:24-slim AS runtime
ENV NODE_ENV=production
WORKDIR /app

# Pull in the latest OS security patches (the base image can lag a few days
# behind debian security updates, e.g. libgnutls30), then clean the apt cache.
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

# Only the server's runtime deps (the workspace libs are bundled into dist and
# listed as devDependencies, so --omit=dev correctly skips them).
COPY packages/server/package.json ./
RUN npm install --omit=dev && npm cache clean --force

COPY --from=build /repo/packages/server/dist ./dist
COPY --from=build /repo/packages/server/config ./config

# Run as an unprivileged user.
RUN useradd --create-home --uid 10001 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
CMD ["node", "dist/index.js"]

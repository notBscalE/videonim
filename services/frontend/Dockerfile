# Base-image registry prefix (include a trailing slash). Empty default → public
# Docker Hub. CI / Fly users route base images through their registry:
#   --build-arg REGISTRY=<host>/docker/
ARG REGISTRY=

# --- build stage: compile the React app ---
FROM ${REGISTRY}node:24-alpine AS build
WORKDIR /app

COPY package.json ./
RUN npm install

COPY . .
RUN npm run build

# --- runtime stage: serve static files via unprivileged nginx ---
FROM ${REGISTRY}nginxinc/nginx-unprivileged:1.27-alpine
# Pull in the latest Alpine security patches (base image lags behind apk
# advisories, e.g. libxml2/musl/nghttp2/zlib). Needs root; the base image's
# unprivileged user (101) is restored afterwards.
USER root
RUN apk update && apk upgrade --no-cache
USER 101
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8080

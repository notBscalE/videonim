# --- build stage: install all deps and compile TypeScript ---
FROM lucybscale.jfrog.io/docker/node:24-slim AS build
WORKDIR /app
COPY package.json ./
RUN npm install
COPY tsconfig.json tsup.config.ts ./
COPY src ./src
RUN npm run build

# --- runtime stage: production deps only, non-root ---
FROM lucybscale.jfrog.io/docker/node:24-slim AS runtime
ENV NODE_ENV=production
WORKDIR /app

COPY package.json ./
RUN npm install --omit=dev && npm cache clean --force

COPY --from=build /app/dist ./dist
COPY config ./config

# Run as an unprivileged user.
RUN useradd --create-home --uid 10001 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
CMD ["node", "dist/index.js"]

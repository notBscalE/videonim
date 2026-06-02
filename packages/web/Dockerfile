# --- build stage: compile the React app ---
FROM lucybscale.jfrog.io/docker/node:20-alpine AS build
WORKDIR /app

COPY package.json ./
RUN npm install

COPY . .
RUN npm run build

# --- runtime stage: serve static files via unprivileged nginx ---
FROM lucybscale.jfrog.io/docker/nginxinc/nginx-unprivileged:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8080

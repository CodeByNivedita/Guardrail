# --- Build stage ---
FROM node:20-alpine AS build

ARG VITE_GATEWAY_API_KEY=""

WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install

COPY . .

# Same-origin deployment: nginx proxies /api on this domain to the
# backend container, so the frontend just calls relative /api paths.
ENV VITE_API_BASE_URL=""
ENV VITE_GATEWAY_API_KEY=${VITE_GATEWAY_API_KEY}
RUN npm run build

# --- Serve stage ---
FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]

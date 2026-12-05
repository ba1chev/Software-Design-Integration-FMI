# Web UI: built with Vite, served by nginx, which
# also forwards /api to the Twin API container.
FROM node:26-alpine AS build
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web .
RUN npm run build

FROM nginx:1.29-alpine
COPY deploy/images/local/web/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /web/dist /usr/share/nginx/html

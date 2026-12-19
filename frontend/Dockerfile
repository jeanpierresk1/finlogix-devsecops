FROM nginxinc/nginx-unprivileged:1.27-alpine

# Parchear paquetes del sistema (CVE criticos detectados por Trivy)
USER root
RUN apk upgrade --no-cache

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html

# La imagen vuelve a correr como 'nginx' (uid 101, no-root) en el puerto 8080
USER 101
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1:8080/ >/dev/null || exit 1

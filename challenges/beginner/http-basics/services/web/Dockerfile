FROM nginxinc/nginx-unprivileged:1.30.6-alpine
# The default is one process per CPU core, which can exceed the limit of the lab.
RUN sed -i 's/^worker_processes .*/worker_processes 1;/' /etc/nginx/nginx.conf \
    && grep -q '^worker_processes 1;' /etc/nginx/nginx.conf
COPY default.conf /etc/nginx/conf.d/default.conf
COPY site /usr/share/nginx/html
ENTRYPOINT []
CMD ["nginx", "-g", "daemon off;"]

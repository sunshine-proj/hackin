FROM nginxinc/nginx-unprivileged:1.30.6-alpine
COPY default.conf /etc/nginx/conf.d/default.conf
COPY site /usr/share/nginx/html
ENTRYPOINT []
CMD ["nginx", "-g", "daemon off;"]

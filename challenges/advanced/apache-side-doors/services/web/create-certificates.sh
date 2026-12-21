# Certificates for the lab only: one for the server, and three for clients.
set -eu
mkdir -p /srv/tls/clients
cd /srv/tls

authority() { # FILE NAME
  openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj "/CN=$2" \
    -keyout "/tmp/$1.key" -out "$1.crt"
}
client() { # FILE AUTHORITY NAME
  openssl req -newkey rsa:2048 -nodes -subj "/CN=$3" -keyout "/tmp/$1.key" -out "/tmp/$1.csr"
  openssl x509 -req -in "/tmp/$1.csr" -days 3650 -CA "$2.crt" -CAkey "/tmp/$2.key" -out "/tmp/$1.crt"
  cat "/tmp/$1.crt" "/tmp/$1.key" > "clients/$1.pem"
}

openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj /CN=archive.example \
  -keyout server.key -out server.crt
authority partners-ca "Partners of the archive"
authority stranger-ca "Somebody else"
client library partners-ca city-library
client former partners-ca old-museum
client forged stranger-ca city-library

rm stranger-ca.crt /tmp/*.key /tmp/*.csr /tmp/*.crt
chown 1000 server.key clients/*

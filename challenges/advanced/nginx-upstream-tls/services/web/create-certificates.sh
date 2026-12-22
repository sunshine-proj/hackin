# Authorities and certificates for the lab only. Each service gets an honest certificate,
# and the impostors get theirs.
set -eu
mkdir -p /srv/tls/workshop /srv/network
cd /tmp

authority() { # FILE NAME
  openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj "/CN=$2" \
    -addext basicConstraints=critical,CA:true -addext keyUsage=critical,keyCertSign,cRLSign \
    -keyout "$1.key" -out "$1.crt" 2>/dev/null
}
# SERVICE VARIANT NAME AUTHORITY [openssl x509 options]
certificate() {
  directory="/srv/network/$1/$2"
  mkdir -p "$directory"
  openssl req -newkey rsa:2048 -nodes -subj "/CN=$3" -keyout "$directory/key.pem" -out request.csr 2>/dev/null
  printf 'subjectAltName=DNS:%s\nbasicConstraints=CA:false\n' "$3" > extensions
  authority=$4
  shift 4
  if [ "$authority" = self ]; then
    openssl x509 -req -in request.csr -key "$directory/key.pem" -days 3650 -extfile extensions \
      -out "$directory/cert.pem" "$@" 2>/dev/null
  else
    openssl x509 -req -in request.csr -CA "$authority.crt" -CAkey "$authority.key" -days 3650 \
      -extfile extensions -out "$directory/cert.pem" "$@" 2>/dev/null
  fi
}
answer() { # SERVICE VARIANT TEXT
  mkdir -p "/srv/network/$1/$2"
  echo "$3" > "/srv/network/$1/$2/answer.txt"
}

authority internal "Internal authority of the shop"
authority provider-root "Payment provider root"
authority workshop "Workshop test authority"
# The provider signs with an intermediate authority.
openssl req -newkey rsa:2048 -nodes -subj "/CN=Payment provider servers" -keyout provider.key \
  -out provider.csr 2>/dev/null
printf 'basicConstraints=critical,CA:true\nkeyUsage=critical,keyCertSign,cRLSign\n' > ca-extensions
openssl x509 -req -in provider.csr -CA provider-root.crt -CAkey provider-root.key -days 3650 \
  -extfile ca-extensions -out provider.crt 2>/dev/null

honest="Orders from orders.internal"
certificate orders honest orders.internal internal
answer orders honest "$honest"
certificate orders self-signed orders.internal self
certificate orders neighbour printer.internal internal
certificate orders expired orders.internal internal -not_before 20240101000000Z -not_after 20250101000000Z
# The certificate of last year, whose key was stolen. It was revoked.
certificate orders stolen orders.internal internal
for variant in self-signed neighbour expired stolen; do
  answer orders $variant "Forged answer, from somebody else"
done

certificate payments honest payments.example provider
cat provider.crt >> /srv/network/payments/honest/cert.pem
answer payments honest "Payments from payments.example"
certificate payments workshop payments.example workshop
certificate payments self-signed payments.example self
for variant in workshop self-signed; do
  answer payments $variant "Forged answer, from somebody else"
done

certificate stock honest stock.internal internal
answer stock honest "Stock from stock.internal"
certificate stock self-signed stock.internal self
answer stock self-signed "Forged answer, from somebody else"
answer stock-plain honest "Stock from stock.internal"
answer stock-plain forged "Forged answer, from somebody else"

# A list of revoked certificates, which contains the stolen one.
mkdir ca
touch ca/index.txt
cat > ca.conf <<'CONF'
[ca]
default_ca = internal
[internal]
database = /tmp/ca/index.txt
certificate = /tmp/internal.crt
private_key = /tmp/internal.key
default_md = sha256
default_crl_days = 3650
CONF
openssl ca -config ca.conf -revoke /srv/network/orders/stolen/cert.pem -crl_reason keyCompromise 2>/dev/null
openssl ca -config ca.conf -gencrl -out /srv/tls/internal.crl 2>/dev/null

cp internal.crt /srv/tls/internal-ca.crt
cp provider-root.crt /srv/tls/provider-root.crt
cat internal.crt provider-root.crt workshop.crt > /srv/tls/all-authorities.crt
# Every developer of the shop has the test authority, with its key.
cp workshop.crt workshop.key /srv/tls/workshop/
chmod 644 /srv/tls/workshop/workshop.key
rm -rf /tmp/*
chown -R 101:101 /srv/network

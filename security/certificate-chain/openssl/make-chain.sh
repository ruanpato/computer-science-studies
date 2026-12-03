#!/bin/sh
# Makes a test authority and a certificate, with one command for each step: a root, an intermediate signed by the
# root, and the certificate of the server party.test, signed by the intermediate. For study only.
#
#   sh openssl/make-chain.sh FOLDER
#
# The keys have no password and the dates are fixed, so that the examples stay the same for years. The real ones
# do neither: the key of a root stays off the network, and the certificate of a server lasts weeks.
set -eu
PKI=${1:?the folder to write, such as build/pki}
CONFIGURATION=$(dirname "$0")/extensions.cnf
mkdir -p "$PKI"
umask 077 # only the owner reads the keys

# 1. A key pair for each of the three. The file has the private key, and the public one comes out of it.
for name in root kitchen party; do
    openssl genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$PKI/$name.key"
done

# 2. The root signs a certificate for itself: subject and issuer are the same.
openssl req -x509 -new -key "$PKI/root.key" -sha256 -subj "/O=Anthill/CN=Anthill Root" \
    -not_before 20260101000000Z -not_after 20560101000000Z \
    -config "$CONFIGURATION" -extensions root -out "$PKI/root.crt"

# 3. The intermediate asks: a signing request has its name and its public key, signed with its private key, which
#    shows that it has that key.
openssl req -new -key "$PKI/kitchen.key" -sha256 -subj "/O=Anthill/CN=Anthill Kitchen" \
    -config "$CONFIGURATION" -out "$PKI/kitchen.csr"

# 4. The root signs. The extensions come from the authority and not from the request.
openssl x509 -req -in "$PKI/kitchen.csr" -CA "$PKI/root.crt" -CAkey "$PKI/root.key" -sha256 \
    -not_before 20260101000000Z -not_after 20460101000000Z \
    -extfile "$CONFIGURATION" -extensions intermediate -out "$PKI/kitchen.crt"

# 5. The same for the server, with the intermediate in the place of the root.
openssl req -new -key "$PKI/party.key" -sha256 -subj "/O=Anthill/CN=party.test" \
    -config "$CONFIGURATION" -out "$PKI/party.csr"
openssl x509 -req -in "$PKI/party.csr" -CA "$PKI/kitchen.crt" -CAkey "$PKI/kitchen.key" -sha256 \
    -not_before 20260101000000Z -not_after 20360101000000Z \
    -extfile "$CONFIGURATION" -extensions server -out "$PKI/party.crt"

# 6. A server sends its certificate and the intermediate. The root is not sent: who verifies has to have it.
cat "$PKI/party.crt" "$PKI/kitchen.crt" > "$PKI/party-chain.crt"

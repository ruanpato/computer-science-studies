#!/bin/sh
# Makes certificates that a verifier has to refuse, and a few that it has to accept, in the folder where
# make-chain.sh left the test authority. chain/cases.py says what each one is for.
#
#   sh openssl/make-cases.sh FOLDER
set -eu
PKI=${1:?the folder where make-chain.sh wrote}
CONFIGURATION=$(dirname "$0")/extensions.cnf
REVOCATION=$(dirname "$0")/revocation.cnf
export PKI
umask 077

START=20260101000000Z
END=20360101000000Z
DIGEST=sha256

# Shows what a command printed only when it fails.
quietly() {
    if ! "$@" > "$PKI/openssl.log" 2>&1; then
        cat "$PKI/openssl.log" >&2
        return 1
    fi
}

key() { # name, bits
    openssl genpkey -quiet -algorithm RSA -pkeyopt "rsa_keygen_bits:$2" -out "$PKI/$1.key"
}

root() { # file, subject, key, section
    openssl req -x509 -new -key "$PKI/$3.key" -sha256 -subj "$2" -not_before $START -not_after 20560101000000Z \
        -config "$CONFIGURATION" -extensions "$4" -out "$PKI/$1.crt"
}

# Signs a certificate for a subject and its key. More options for openssl x509 may follow.
certificate() { # file, subject, key, issuer, key of the issuer, section, options...
    file=$1 subject=$2 subject_key=$3 issuer=$4 issuer_key=$5 section=$6
    shift 6
    openssl req -new -key "$PKI/$subject_key.key" -sha256 -subj "$subject" -config "$CONFIGURATION" \
        -out "$PKI/$file.csr"
    quietly openssl x509 -req -in "$PKI/$file.csr" -CA "$PKI/$issuer.crt" -CAkey "$PKI/$issuer_key.key" \
        "-$DIGEST" -not_before $START -not_after $END -extfile "$CONFIGURATION" -extensions "$section" \
        "$@" -out "$PKI/$file.crt"
}

PARTY=/O=Anthill/CN=party.test
key other 2048
key weak 1024

# Dates.
certificate expired "$PARTY" party kitchen kitchen server -not_after 20260201000000Z
certificate future "$PARTY" party kitchen kitchen server -not_before 20350101000000Z
certificate old-kitchen "/O=Anthill/CN=Anthill Kitchen" kitchen root root intermediate -not_after 20260201000000Z

# Issuers. The second root has the name of the first, and the third does not.
root impostor "/O=Anthill/CN=Anthill Root" other root
root stranger "/O=Snail Mail/CN=Snail Mail Root" other root
certificate by-stranger "$PARTY" party stranger other server
certificate by-impostor "$PARTY" party impostor other server
certificate by-server "/O=Anthill/CN=sweets.party.test" other party party server

# Limits of an authority.
certificate pantry "/O=Anthill/CN=Anthill Pantry" other kitchen kitchen intermediate
certificate by-pantry "$PARTY" party pantry other server
certificate no-signing "/O=Anthill/CN=Anthill Signature" other root root without_certificate_signing
certificate by-no-signing "$PARTY" party no-signing other server
certificate unsaid "/O=Anthill/CN=Anthill Whisper" other root root without_constraints
certificate by-unsaid "$PARTY" party unsaid other server
root old-root "/O=Anthill/CN=Anthill Grandmother" other without_constraints
certificate by-old-root "$PARTY" party old-root other server
certificate constrained "/O=Anthill/CN=Anthill Guests" other root root intermediate_for_party
certificate by-constrained "$PARTY" party constrained other server

# The kitchen again, with the same key and its name in other letters.
certificate shouting "/O=ANTHILL/CN=ANTHILL KITCHEN" kitchen root root intermediate

# Extensions, names and uses.
certificate unknown-critical "$PARTY" party kitchen kitchen unknown_critical
certificate unknown "$PARTY" party kitchen kitchen unknown
certificate client "$PARTY" party kitchen kitchen client
certificate common-name "$PARTY" party kitchen kitchen without_alternative_name

# Weak signatures.
DIGEST=sha1
certificate sha1 "$PARTY" party kitchen kitchen server
DIGEST=sha256
certificate short-key "$PARTY" weak kitchen kitchen server

# Lists of revoked certificates. The authority keeps an index of them, which here starts empty.
revocation_list() { # file, authority, revoked certificate or nothing, next update
    NAME=$2
    export NAME
    : > "$PKI/$NAME.index"
    echo 01 > "$PKI/$NAME.number"
    if [ -n "$3" ]; then
        quietly openssl ca -config "$REVOCATION" -cert "$PKI/$NAME.crt" -keyfile "$PKI/$NAME.key" \
            -revoke "$PKI/$3.crt" -crl_reason keyCompromise
    fi
    quietly openssl ca -config "$REVOCATION" -cert "$PKI/$NAME.crt" -keyfile "$PKI/$NAME.key" \
        -gencrl -crl_lastupdate $START -crl_nextupdate "$4" -out "$PKI/$1.crl"
}
certificate revoked "$PARTY" party kitchen kitchen server
revocation_list kitchen kitchen revoked $END
revocation_list root root "" $END
revocation_list root-without-kitchen root kitchen $END
revocation_list old-list kitchen "" 20260201000000Z

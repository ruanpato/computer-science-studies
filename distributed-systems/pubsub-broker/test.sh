#!/bin/sh
# Checks the format with gofmt and the code with go vet, and runs every test with the race detector. ./run starts
# Mosquitto as the service mqtt, and the tests compare it with this broker when they find it.
set -e
unformatted=$(gofmt -l .)
if [ -n "$unformatted" ]; then
    echo "gofmt would change these files; run gofmt -w . to fix them:"
    echo "$unformatted"
    exit 1
fi
go vet ./...
if [ -z "$MQTT_REFERENCE" ] && getent hosts mqtt > /dev/null 2>&1; then
    MQTT_REFERENCE=mqtt:1883
    export MQTT_REFERENCE
fi
if [ -n "$MQTT_REFERENCE" ]; then
    echo "comparing with Mosquitto at $MQTT_REFERENCE"
else
    echo "no Mosquitto to compare with: those tests are skipped"
fi
go test -race "$@" ./...

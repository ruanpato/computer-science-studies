#!/bin/sh
# Builds pubsub and starts the broker, the sensors, the edge node and a subscriber, until Ctrl+C. The flags are those
# of pubsub up: sh start.sh --dashboard, sh start.sh --sensors 20 --every 500ms,noise=100ms.
set -e
cd "$(dirname "$0")"
go build -buildvcs=false -o build/pubsub ./cmd/pubsub
exec build/pubsub up "$@"

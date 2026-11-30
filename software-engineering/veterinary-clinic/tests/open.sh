#!/bin/sh
# Checks that the login page loads from the web service, and prints its address on this machine, where the
# service publishes the repository on port 8080.
#
#   sh tests/open.sh
set -u
page=software-engineering/veterinary-clinic/login.php
if ! python3 -c "import sys, urllib.request; urllib.request.urlopen(sys.argv[1])" "http://web/$page"; then
    echo "The web service did not answer for $page." >&2
    exit 1
fi
echo "The scheduling system is served, with the sample data loaded. Open the login page in a browser:"
echo "  http://127.0.0.1:8080/$page"
echo "The employees teste and corujinha log in with the password local-only. The clients cliente,"
echo "gumercinda, astrogildo and clotilde have the same password, and stay on the login page."
echo "./run --stop-services stops the web service."

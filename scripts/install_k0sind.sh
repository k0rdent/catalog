#!/bin/bash
set -euo pipefail

# Latest release unless K0SIND_VERSION (a tag, e.g. v1.6.1) is set
base=https://github.com/k0sind/k0sind/releases
if [ -n "${K0SIND_VERSION:-}" ]; then url=$base/download/$K0SIND_VERSION; else url=$base/latest/download; fi
curl -fLo ./k0sind "$url/k0sind-linux-amd64"
chmod +x ./k0sind
sudo mv ./k0sind /usr/local/bin/k0sind
k0sind version

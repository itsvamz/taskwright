#!/bin/bash
# Reference solution: apply the feature patch to the repository at the base commit.
set -euo pipefail
cd {{ workdir }}
git apply --whitespace=nowarn /solution/feature.patch

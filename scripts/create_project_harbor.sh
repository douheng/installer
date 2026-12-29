#!/usr/bin/env bash

# Copyright 2018 The KubeSphere Authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# DouHeng: configure the target explicitly. Never pass passwords in curl arguments.
set +x
URL="${HARBOR_URL:?Set HARBOR_URL including scheme}"
URL="${URL%/}"
IP="${HARBOR_REGISTRY:-${URL#*://}}"
HARBOR_USER="${HARBOR_USER:?Set HARBOR_USER}"
if [[ -n "${HARBOR_PASSWORD_FILE:-}" ]]; then
    PASSWD=$(cat -- "$HARBOR_PASSWORD_FILE") || exit 1
else
    PASSWD="${HARBOR_PASSWORD:?Set HARBOR_PASSWORD_FILE or HARBOR_PASSWORD}"
fi
unset HARBOR_PASSWORD
[[ -n "$PASSWD" && "$IP" != */* && "$IP" != *@* && "$URL" =~ ^https?://[^/@[:space:]]+$ ]] || exit 1
harbor_api() {
    local auth
    auth=$(printf '%s:%s' "$HARBOR_USER" "$PASSWD" | base64 | tr -d '\r\n') || return 1
    printf 'header = "Authorization: Basic %s"\n' "$auth" | curl -q --config - "$@"
}

harbor_projects=(library
    kubesphere
    calico
    coredns
    openebs
    csiplugin
    minio
    mirrorgooglecontainers
    osixia
    prom
    thanosio
    jimmidyson
    grafana
    elastic
    istio
    jaegertracing
    jenkins
    weaveworks
    openpitrix
    joosthofman
    nginxdemos
    fluent
    kubeedge
)

for project in "${harbor_projects[@]}"; do
    echo "creating $project"
    harbor_api -X POST -H "Content-Type: application/json" "${URL}/api/v2.0/projects" -d "{ \"project_name\": \"${project}\", \"public\": true}"
done

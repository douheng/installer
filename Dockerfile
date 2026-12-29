FROM kubespheredev/shell-operator:v1.0.0-beta.5-alpine3.16

ENV  ANSIBLE_ROLES_PATH /kubesphere/installer/roles
WORKDIR /kubesphere
ADD controller/* /hooks/kubesphere/

COPY LICENSE NOTICE COPYRIGHT LICENSING.md COMMERCIAL.md THIRD_PARTY_NOTICES.md SUPPLEMENT.md TRADEMARK.md MODIFICATIONS.md /usr/share/doc/douheng/
COPY LICENSES/LicenseRef-PanShu-Community-1.0.txt /usr/share/doc/douheng/LICENSES/
ADD roles /kubesphere/installer/roles
ADD env /kubesphere/results/env
ADD playbooks /kubesphere/playbooks

#RUN chown kubesphere:kubesphere -R /kubesphere /hooks/kubesphere
USER kubesphere

#!/bin/bash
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
#Directory where the backup images
BACKUP_DIR="/mnt"
#The path of images_pull.lists file
IMAGES_LIST_FILE_PATH="$HOME"
#The script will automatically check whether the target harbor contains the project in images_pull.lists. If it doesn't exists, it will automatically create the project and default type is public.
PROJECT_PUBLIC="true"
#Load images to local system.
for image in `ls -l $BACKUP_DIR|awk '{print $9}'`;do docker load < $BACKUP_DIR/$image;done

#Clear docker_pull.lists contents every time it is executed
if [ -f "$IMAGES_LIST_FILE_PATH/images_push.lists" ]; then
  rm -f "$IMAGES_LIST_FILE_PATH/images_push.lists"
fi

#Search current project with images.
REPOS=$(cat $IMAGES_LIST_FILE_PATH/images_pull.lists | awk -F '/' '{ print $2}'|sort|uniq)
#Search target all project.
PROJECTS=$(harbor_api -X GET -H 'accept: application/json' "${URL}/api/v2.0/projects?&page_size=0"|sed 's/,/\n/g'|grep -w name|awk -F '"' '{print $4}')
for repo in ${REPOS}
do
	#Search current project in target harbor projects, create project when current project doesn't exist in target harbor
	repo_search=$(echo ${PROJECTS}|grep -wo "${repo}")
   if [ "${repo_search}" != "${repo}" ]; then
	   echo "creating ${repo}" && harbor_api -X POST -H "Content-Type: application/json" "${URL}/api/v2.0/projects" -d "{ \"project_name\": \"${repo}\", \"public\": $PROJECT_PUBLIC }"
   fi
   done
#login harbor, if login failed, exit shell.
LOGIN_INFO=$(printf '%s' "$PASSWD" | docker login "$IP" -u "$HARBOR_USER"  --password-stdin | grep -wo "Succeeded")
if [ "${LOGIN_INFO}" != "Succeeded" ]; then exit; fi
#list images from the file of docker_pull.lists, Re-tag and push to target harbor.
for image_list in $(cat $IMAGES_LIST_FILE_PATH/images_pull.lists|sed 's/ /\n/g')
do
	IMAGES_REPO=$(echo $image_list | awk -F '/' '{ print $2}'|sort|uniq)
	TAG=$(echo $image_list | awk -F '/' '{ print $3}' |sort|uniq)
        docker tag $image_list ${IP}"/"${IMAGES_REPO}"/"${TAG}
        docker push ${IP}"/"${IMAGES_REPO}"/"${TAG} |tee -a $IMAGES_LIST_FILE_PATH/images_push.lists
done

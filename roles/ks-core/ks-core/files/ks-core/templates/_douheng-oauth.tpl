{{/* A rolling upgrade must not silently change a public client while older pods run. */}}
{{- define "douheng.managedOAuth" -}}
{{- $mode := toString .Values.console.managedOAuth -}}
{{- if not (has $mode (list "auto" "true" "false")) -}}{{ fail "console.managedOAuth must be auto, true or false" }}{{- end -}}
{{- $old := lookup "v1" "Secret" .Release.Namespace (printf "%s-console-oauth" .Release.Name) -}}
{{- $compatible := true -}}
{{- range $tag := list .Values.image.ks_console_tag .Values.image.ks_apiserver_tag -}}
  {{- if not (regexMatch "^v?[0-9]+[.][0-9]+[.][0-9]+$" (toString $tag)) -}}
    {{- $compatible = false -}}
  {{- else if not (semverCompare "=1.0.0 || =1.1.0 || >=1.8.1" (toString $tag)) -}}
    {{- $compatible = false -}}
  {{- end -}}
{{- end -}}
{{- if or (eq $mode "true") (and (eq $mode "auto") (or $old (and .Release.IsInstall $compatible))) -}}yes{{- end -}}
{{- end -}}

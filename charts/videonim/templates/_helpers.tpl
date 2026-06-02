{{/*
Shared template helpers. Names follow the chart/release so the rendered
Deployment names match the previous raw manifests (videonim-server, videonim-web).
*/}}

{{/* Base name (chart name, overridable). */}}
{{- define "videonim.name" -}}
{{- default .Chart.Name .Values.name_override | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{/* Fully-qualified release name. Collapses "videonim-videonim" to "videonim". */}}
{{- define "videonim.fullname" -}}
{{- if .Values.fullname_override -}}
{{- .Values.fullname_override | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- $name := default .Chart.Name .Values.name_override -}}
{{- if contains $name .Release.Name -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}
{{- end -}}

{{/* Common metadata labels applied to every object. */}}
{{- define "videonim.labels" -}}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name (.Chart.Version | replace "+" "_") }}
app.kubernetes.io/name: {{ include "videonim.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
{{- end -}}

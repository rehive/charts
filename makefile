# Makefile for publishing Helm charts

CHART_NAME ?= rehive-service
CHART_DIR := $(CHART_NAME)
CHART_YAML := $(CHART_DIR)/Chart.yaml
CHART_VERSION := $(shell grep 'version:' $(CHART_YAML) | awk '{print $$2}')
GCP_REGION := europe-west4
GCP_PROJECT_ID := rehive-services
GCP_REPOSITORY := rehive-helm-charts

.PHONY: create-chart
create-chart:
	helm create $(CHART_NAME)

.PHONY: package-chart
package-chart:
	helm package $(CHART_NAME)

.PHONY: move-chart
move-chart:
	mv $(CHART_NAME)-$(CHART_VERSION).tgz docs

.PHONY: update-index
update-index:
	helm repo index docs --url https://rehive.github.io/charts

# Through Cloud Build: under certificate-based access the registry refuses a local helm login
# (scripts/cloudbuild-helm-push.yaml). docs/.push.gcloudignore (generated, gitignored) uploads
# only this chart's .tgz.
.PHONY: push-gcloud
push-gcloud:
	printf '*\n!$(CHART_NAME)-$(CHART_VERSION).tgz\n' > docs/.push.gcloudignore
	gcloud builds submit docs --project=$(GCP_PROJECT_ID) --config=scripts/cloudbuild-helm-push.yaml \
	  --ignore-file=.push.gcloudignore \
	  --substitutions=_CHART=$(CHART_NAME)-$(CHART_VERSION).tgz,_REGION=$(GCP_REGION),_REPOSITORY=$(GCP_REPOSITORY)

.PHONY: publish
publish: package-chart move-chart update-index push-gcloud

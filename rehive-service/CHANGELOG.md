# Change Log

This file documents all notable changes to Rehive Service Helm Chart. The release
numbering uses [semantic versioning](http://semver.org).

## v1.7.0 - 2026-12-22

With `secretManager` off, the chart renders the same manifests as 1.6.0 apart from the `helm.sh/chart` label and a comment in the migration Job (checked with `helm template` against the default and test values). With it on, the pods mount a new `SecretProviderClass`; no values need to change.

### Fixed
- A release that adds a key to `secretManager.keys` could start pods without it, because Helm applied the changed `SecretProviderClass` after the Deployments. The pods now either get every key in the release or do not start, so no restart is needed after adding a key. Changing the value of an existing key still needs one.
- The migration Job gets a key added in the same release (it used the previous release's list before).

### Changed
- The `SecretProviderClass` the pods mount is now named `<release>-secret-manager-<hash>`, where the hash covers its spec (project, location, prefix and keys). It is a Helm hook (`pre-install,pre-upgrade,pre-rollback`, weight `-10`), so it exists before the migration Job and the new pods, and the previous one stays until the upgrade succeeds. Old ones are deleted by a `post-upgrade` hook, the current one by a `post-delete` hook.
- `<release>-secret-manager` is still rendered as an ordinary resource with the same list, but the chart's pods no longer mount it. It keeps upgrades from, and rollbacks to, chart 1.6.0 and older safe.
- `helm upgrade --no-hooks` and `helm rollback --no-hooks` no longer work for a release with `secretManager` on: the pods would wait for a class that is never created.

### Added
- `tests/rehive-service/test_secret_manager.py`.

## v1.6.0 - 2026-12-10

Backward compatible: with `releaseJob` left disabled, the chart renders byte-identical manifests to 1.5.0 apart from the `helm.sh/chart` label (checked with `helm template` against the chart's defaults, the test values files, and a values set with Secret Manager, migrations, workers, routing and plugins all on).

### Added
- `releaseJob` (disabled by default): an optional Job that runs after each install, upgrade and rollback (`post-install,post-upgrade,post-rollback` hook, weight `10`, `before-hook-creation` delete policy, `backoffLimit: 0`, `activeDeadlineSeconds: 600`), for release tasks that must happen in step with the deploy. A failed run fails the Helm operation. It has its own image tag (required), command, args, env, resources and pod annotations, and its own ServiceAccount (`<release>-release`, an ordinary release resource, token not mounted). See the README, "Release Job".
- `releaseJob.secretManager`: the Job's own Secret Manager secrets (`<environment>--<release>-release--<KEY>` by default), with its own SecretProviderClass and `with-secrets` loader, mounted only into the Job.
- The Job runs as non-root with no privilege escalation, all capabilities dropped, a read-only root filesystem, and emptyDirs for `/tmp` and `HOME`.
- `tests/rehive-service/release-job-values.yaml`.

## v1.5.0 - 2026-12-01

Backward compatible: with the new values left at their defaults, the chart renders byte-identical manifests to 1.4.0 apart from the `helm.sh/chart` label (checked against the chart's default and test values, and our services' values files).

### Added
- `migrations` (disabled by default): runs the migration command in a Job as a Helm hook (`pre-upgrade,post-install`, `backoffLimit: 0`, `activeDeadlineSeconds: 240`). The pod uses the web pod's image, ServiceAccount, scheduling, security contexts, env, envFrom, volumes and `with-secrets` loader. See the README for the pre-upgrade caveats.
- The migration Job's name cuts the release name to 52 characters before `-migrations`, so it stays a valid name at Helm's 53-character release limit.
- README section "Deploying with Flux", including the recommended `deployment.strategy` (`maxUnavailable: 0`, `maxSurge: 1`). The default strategy is unchanged.
- `tests/rehive-service/flux-values.yaml`.

### Changed
- The web and worker container env/envFrom and the web image reference are built by shared helpers (`rehive-service.containerEnv`, `rehive-service.image`), also used by the migration Job. Rendered output is unchanged.

## v1.4.0 - 2026-11-12

Backward compatible: with the new values left at their defaults, every existing values file renders the same manifests as 1.3.0 (checked against 167 values files with `scripts/compat_check.py`; only the `helm.sh/chart` label changes).

### Added
- `secretManager` (disabled by default): loads secrets from Google Secret Manager through the GKE Secret Manager add-on, one regional secret per key named `<environment>--<service>--<KEY>`. Renders a `SecretProviderClass` and a `with-secrets` loader ConfigMap, mounts both into web and worker pods, prefixes every command with the loader, adds the GKE metadata server node selector, and annotates the web Deployment with `rehive.com/entrypoint` and `rehive.com/min-rdeploy` for rdeploy. No Kubernetes Secret is created. See the README.
- `env`: plain, non-secret environment variables for web and worker pods.
- `scripts/compat_check.py` and `tests/rehive-service/secret-manager-values.yaml` in the repo, for checking releases.

### Changed
- Volumes, volume mounts, node selectors and commands for web and worker pods are now built by shared helpers. Rendered output is unchanged when `secretManager` is off.

## v1.3.0 - 2026-07-10

### Added
- Gateway API support (`httpRoute`, disabled by default): renders an HTTPRoute attached to a shared Gateway (e.g. GKE Gateway with a Google Application Load Balancer), plus optional GKE `HealthCheckPolicy` and `GCPBackendPolicy` passthroughs targeting the Service. This is the standard routing path for new services; existing hand-applied routes can be adopted into a release later via Helm ownership labels/annotations (name overrides are provided for resources whose names don't match the chart's defaults).
- Optional per-worker `strategy` override. The default remains the zero-downtime RollingUpdate (`maxUnavailable: 0`, `maxSurge: 2`). Singleton workers such as celery beat schedulers should set `strategy: {type: Recreate}` so two copies never run concurrently during an upgrade.
- `podSecurityContext` and `containerSecurityContext` passthroughs applied to both the web and worker pods (empty by default).
- `serviceAccount.name` value and a `serviceAccountName` helper: pods fall back to the namespace `default` ServiceAccount when `serviceAccount.create` is `false` and no name is given (previously they referenced a ServiceAccount that might not exist).
- `ingress.className` value that sets `spec.ingressClassName`, replacing the deprecated `kubernetes.io/ingress.class` annotation in the default values.
- Documented `imagePullSecrets` in values.yaml.

### Changed
- `ingress.enabled` now defaults to `false` (was `true`). Routing is opt-in: new services should enable `httpRoute`, legacy services enable `ingress`. All known consumers set `ingress.enabled` explicitly, but double-check any values file that relied on the old default.
- Worker deployments now honour `envFromSecret.enabled` and `envFromSecret.name` (previously the secret name was hardcoded to the release name and always mounted).
- Worker pods now run as the chart's ServiceAccount, matching the web deployment (previously they ran as the namespace `default` ServiceAccount). No permission change with default values, but note this if your workers rely on the `default` account's bindings or Workload Identity annotations.
- Worker `ports.containerPort` is now only rendered when `internalPort` is set (celery workers don't listen on a port).
- Common labels now include the standard `app.kubernetes.io/instance` instead of the non-standard `helm.sh/release`. No selectors reference these labels, so this is metadata-only.
- Chart.yaml upgraded to `apiVersion: v2` (requires Helm 3).
- NOTES.txt now prints a compact deploy summary (image, replicas, workers, hosts) plus quick status/log commands instead of the boilerplate "get the application URL" instructions.

### Fixed
- Worker manifests rendered a malformed YAML document separator (`---` joined to the next document's first line), which broke `helm lint` and strict YAML parsers. Helm's own splitter tolerated it, so deploys were unaffected.
- Default values: `redis.secret.key` mistakenly defaulted to `rabbitmq-password`; `rabbitmq.host` example pointed at a patroni host; `vhost`/`user` sat under `redis` (unused) instead of `rabbitmq` (used by the templates).

## v1.2.0 - 2026-07-07

### Added
- PodDisruptionBudget for the web deployment (`deployment.podDisruptionBudget`, enabled by default, `maxUnavailable: 1`) so node drains can't evict all replicas at once. Safe for single-replica deployments.
- Default soft `topologySpreadConstraints` (whenUnsatisfiable: ScheduleAnyway) on the web deployment so replicas spread across nodes; overridable via `deployment.topologySpreadConstraints`. Optional `deployment.affinity` passthrough.
- `service.startupProbe` passthrough so slow-booting pods get a startup grace window (empty by default; configure per service).
- Worker deployments: optional per-worker `lifecycle` (preStop) and `terminationGracePeriodSeconds` (default 60).

### Changed
- Worker `imagePullPolicy` now follows `image.pullPolicy` (was hardcoded `IfNotPresent`).

## v1.1.4 - 2026-06-11
### Added
- Added optional `deployment.nodeSelector` and `deployment.tolerations` values to the main deployment.
- Added optional per-worker `nodeSelector` and `tolerations` values to worker deployments.

## v1.1.3 - 2024-05-10
### Added
- Added default lifecycle hook to the Helm chart to prevent 503 during deployment.
- Updated default rolling update values to speed up deployments.

## v1.1.2 - 2024-05-03

### Removed
- Removed the default lifecycle configuration from the Helm chart.

## v1.1.1 - 2024-10-05

### Added
- Introduced lifecycle configuration in the Helm chart to manage container states more effectively.
- Added a default pre-stop hook to the deployment configuration to help prevent downtime during deployments. This pre-stop hook includes a default `sleep 10` command to delay the termination.

## v1.1.0 - 2023-10-02

### Major Changes

* Added `VERSION` environment variable to the pod to specify the current version of the application.

## v0.1.40

### Major Changes

* Changed the way `command` and `args` are stored in the values file.
  `command` is stored as an array of strings, while `args` are stored as
  key-value pairs of strings (`kwargs`). If an argument is needed to run without
  a value, then explicitly set the value of the argument key to `null`.

* Renamed `envFromSecret.secretName` to `envFromSecret.name` due to redundancy

* Added `vendor` settings to accomodate `azure` specific deployment settings

* Reverted the deployment labels `app=webapp` and `app=$worker.name` for backward
  compatibility.

### Minor Changes

* Added maintainers to Chart.yaml

* Coalesced redis, postgres and rabbitmq settings to plugin settings.

## v0.1.39

### Minor changes

* Reverted our deployments back to the extensions/v1beta1 because chart upgrade
  from extensions/v1beta1 to apps/v1 Deployment is not possible as documented
  [here](https://github.com/helm/helm/issues/6583)


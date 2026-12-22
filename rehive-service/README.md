# rehive-service

rehive-service is a chart that deploys a rehive service on Kubernetes.

## Prerequisites

- Kubernetes 1.9+
- Helm 3

## Installing the Chart

To install the chart with the release name `service-example`:

```console
## Add the rehive charts repository
$ helm repo add rehive https://rehive.github.io/charts

## Install the rehive-service helm chart
$ helm install service-example rehive/rehive-service
```

> **Tip**: List all releases using `helm list`

## Upgrading the Chart


## Uninstalling the Chart

To uninstall/delete the `service-example` deployment:

```console
$ helm uninstall service-example
```

The command removes all the Kubernetes components associated with the chart and deletes the release.

## Configuration

The following table lists the configurable parameters of the rehive-service chart and their default values.

| Parameter | Description | Default |
| --------- | ----------- | ------- |
| `deployment.replicaCount` | Number of pods for the deployment | `3` |
| `deployment.resources` | CPU/Memory limits of the deployment pods | `{}` |
| `deployment.command` | Command array to run after the deployment pods are ready | `['gunicorn', 'config.wsgi:application']` |
| `deployment.args` | Args for the command to run. These are key-value pairs for kwargs and null keys for args. | `{'config': 'file:config/gunicorn.py'}` |
| `deployment.nodeSelector` | Node labels for scheduling the deployment pods (e.g. pin to a node pool) | `{}` |
| `deployment.tolerations` | Tolerations for the deployment pods (e.g. tolerate a dedicated node pool taint) | `[]` |
| `workers.deployments[].nodeSelector` | Optional per-worker node labels for scheduling | `{}` |
| `workers.deployments[].tolerations` | Optional per-worker tolerations | `[]` |
| `workers.deployments[].strategy` | Optional per-worker rollout strategy. Set `{type: Recreate}` for singletons like celery beat schedulers so two copies never run concurrently. | RollingUpdate, `maxUnavailable: 0`, `maxSurge: 2` |
| `image.repository` | Docker image containing the service's source | `rehive/example` |
| `image.tag` | Docker image tag to use for the deployment. This is usually set to a version. | `latest` |
| `image.pullPolicy` | Image pull policy | `IfNotPresent` |
| `imagePullSecrets` | Secret for pulling images from a private registry, e.g. `{name: my-registry-secret}` | `{}` |
| `podSecurityContext` | Pod-level securityContext applied to web and worker pods | `{}` |
| `containerSecurityContext` | Container-level securityContext applied to web and worker containers | `{}` |
| `service.name` | Service name for the nginx-ingress service | `nginx` |
| `service.type` | Load balancer service type | `ClusterIP` |
| `service.externalPort` | Public facing port for the load balancer service | `80` |
| `service.internalPort` | Internal service port for the pods | `8000` |
| `service.livenessProbe` | Liveness Probe for the pods. (See [docs](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-probes/)) | |
| `service.readinessProbe` | Readiness Probe for pods. (See [docs](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-probes/)) | |
| `envFromSecret.enabled` | Load environment from secrets with the same name `Release.Name` (applies to web and worker pods) | `true` |
| `envFromSecret.name` | Name of the secret to load environment variables from. If empty string given then k8s secret with the name of `Release.Name` is used | `""` |
| `env` | Plain, non-secret environment variables for web and worker pods, as a map (e.g. `{ALLOWED_HOSTS: "*"}`) | `{}` |
| `secretManager.enabled` | Load secrets from Google Secret Manager (see below) | `false` |
| `secretManager.environment` | `staging` or `production`, the first part of each secret name. Required when enabled | `""` |
| `secretManager.service` | Second part of each secret name | `Release.Name` |
| `secretManager.prefix` | Overrides the whole `<environment>--<service>--` prefix | `""` |
| `secretManager.project` | Google Cloud project holding the secrets | `rehive-services` |
| `secretManager.location` | Region of the regional secrets; must match the cluster's | `europe-west4` |
| `secretManager.keys` | Environment variable names to load, one secret each | `[]` |
| `secretManager.mountPath` | Where the secrets are mounted as files | `/var/run/secrets/rehive` |
| `secretManager.loaderPath` | Path of the `with-secrets` loader that wraps every command | `/opt/rehive/bin/with-secrets` |
| `secretManager.minRdeploy` | Oldest rdeploy whose `manage`/`shell` support this setup (Deployment annotation) | `0.5.0` |
| `deployment.strategy` | Rollout strategy of the web Deployment. Flux-deployed services should set `{type: RollingUpdate, rollingUpdate: {maxUnavailable: 0, maxSurge: 1}}` (see "Deploying with Flux") | RollingUpdate, `maxUnavailable: 25%`, `maxSurge: 25%` |
| `migrations.enabled` | Run migrations in a Helm hook Job (`pre-upgrade,post-install`) before new web pods roll out (see "Migrations") | `false` |
| `migrations.command` | Migration command; wrapped by the `with-secrets` loader when Secret Manager is on | `["python", "manage.py", "migrate", "--noinput"]` |
| `migrations.activeDeadlineSeconds` | Time limit for the migration Job; keep it under the deploy timeout | `240` |
| `migrations.resources` | Resources of the migration container; empty uses `deployment.resources` | `{}` |
| `releaseJob.enabled` | Run an optional Job after each install, upgrade and rollback, with its own ServiceAccount and secrets (see "Release Job") | `false` |
| `releaseJob.image.repository` | Image of the Job | `image.repository` |
| `releaseJob.image.tag` | Image tag of the Job. Required when enabled | `""` |
| `releaseJob.image.pullPolicy` | Image pull policy of the Job | `image.pullPolicy` |
| `releaseJob.command` | Container command; empty uses the image's entrypoint. Required with `releaseJob.secretManager` (the loader wraps it) | `[]` |
| `releaseJob.args` | Container args | `[]` |
| `releaseJob.env` | Plain, non-secret environment variables, as a map. The Job also gets `VERSION` and `HOME` | `{}` |
| `releaseJob.resources` | Resources of the Job's container | `{}` |
| `releaseJob.podAnnotations` | Annotations on the Job's pod | `{}` |
| `releaseJob.activeDeadlineSeconds` | Time limit for one run (no retries) | `600` |
| `releaseJob.hookWeight` | Helm hook weight, for ordering among post-* hooks | `10` |
| `releaseJob.homePath` | Writable emptyDir mounted as `HOME` | `/home/release` |
| `releaseJob.nodeSelector` | Node labels for the Job's pod | `deployment.nodeSelector` |
| `releaseJob.tolerations` | Tolerations for the Job's pod | `deployment.tolerations` |
| `releaseJob.podSecurityContext` | Pod securityContext; the image must run as this non-root UID | `runAsNonRoot`, UID/GID/fsGroup `1000`, `RuntimeDefault` seccomp |
| `releaseJob.containerSecurityContext` | Container securityContext | no privilege escalation, all capabilities dropped, read-only root filesystem |
| `releaseJob.serviceAccount.name` | Name of the Job's ServiceAccount, always created by the chart | `<release>-release` |
| `releaseJob.serviceAccount.annotations` | Annotations on the Job's ServiceAccount | `{}` |
| `releaseJob.serviceAccount.automountToken` | Mount a Kubernetes API token in the Job's pod | `false` |
| `releaseJob.secretManager.enabled` | Load the Job's own secrets from Google Secret Manager | `false` |
| `releaseJob.secretManager.environment` | First part of each secret name. Required when enabled | `""` |
| `releaseJob.secretManager.service` | Second part of each secret name | `<release>-release` |
| `releaseJob.secretManager.prefix` | Overrides the whole `<environment>--<service>--` prefix | `""` |
| `releaseJob.secretManager.project` | Google Cloud project holding the secrets | `secretManager.project` |
| `releaseJob.secretManager.location` | Region of the regional secrets | `secretManager.location` |
| `releaseJob.secretManager.mountPath` | Where the secrets are mounted as files | `secretManager.mountPath` |
| `releaseJob.secretManager.loaderPath` | Path of the Job's `with-secrets` loader | `secretManager.loaderPath` |
| `releaseJob.secretManager.keys` | Environment variable names to load, one secret each | `[]` |
| `serviceAccount.create` | Create a ServiceAccount for the pods | `true` |
| `serviceAccount.name` | ServiceAccount name. Defaults to the release name when empty; with `create: false` and no name, pods use the namespace `default` account | `""` |
| `vendor.name` | Name of the vendor to install the manifest. `(aws|gcp|azure)` | `gcp` |
| `httpRoute.enabled` | Create a Gateway API HTTPRoute attached to a shared Gateway (the standard routing path for new services; e.g. GKE Gateway with a Google Application Load Balancer) | `false` |
| `httpRoute.gateway.name` | Name of the shared Gateway to attach to | `external-http` |
| `httpRoute.gateway.namespace` | Namespace of the shared Gateway | `gateway` |
| `httpRoute.hostnames` | Hostnames routed to the service | `[example.services.rehive.com]` |
| `httpRoute.rules` | Custom routing rules; when empty a single rule routes `/` to the service on `service.externalPort` | `[]` |
| `httpRoute.labels` | Extra labels for the HTTPRoute, e.g. `{gateway: external-http}` | `{}` |
| `httpRoute.healthCheckPolicy` | GKE HealthCheckPolicy `spec.default` passthrough targeting the Service (e.g. `{config: {type: HTTP, httpHealthCheck: {requestPath: /readiness}}}`); empty disables it | `{}` |
| `httpRoute.backendPolicy` | GKE GCPBackendPolicy `spec.default` passthrough targeting the Service (e.g. Cloud Armor `securityPolicy`, `timeoutSec`, `logging`); empty disables it | `{}` |
| `httpRoute.nameOverride` | HTTPRoute name, mainly for adopting pre-existing resources | `<release>-external` |
| `httpRoute.healthCheckPolicyName` | HealthCheckPolicy name override | `<release>-health` |
| `httpRoute.backendPolicyName` | GCPBackendPolicy name override | `<release>-backend` |
| `ingress.enabled` | Create ingress resource (legacy nginx-ingress routing) | `false` |
| `ingress.className` | Ingress class (`spec.ingressClassName`) | `nginx` |
| `ingress.hosts` | List of ingress host URLs | `[example.services.rehive.io]` |
| `ingress.annotations` | Annotations for the ingress resources | `{kubernetes.io/tls-acme: "true" }` |
| `ingress.tls` | TLS Settings for Ingress | `[{"hosts": ["example.services.rehive.io"], "secretName": "example-service-tls" }]` |



Specify each parameter using the `--set key=value[,key=value]` argument to `helm install`.

Alternatively, a YAML file that specifies the values for the above parameters can be provided while installing the chart. For example,

```console
$ helm install --name service-example -f values.yaml rehive/rehive-service
```
> **Tip**: You can use the default [values.yaml](values.yaml)

## Secrets from Google Secret Manager

With `secretManager.enabled`, each key in `secretManager.keys` is read from its own regional secret, `projects/<project>/locations/<location>/secrets/<environment>--<service>--<KEY>/versions/latest`, for example `staging--rehive-resources--SECRET_KEY`. No Kubernetes Secret is involved.

1. A `SecretProviderClass` lists the secrets, and the GKE Secret Manager add-on mounts each one as a file named after its key.
2. Every web and worker command is prefixed with the `with-secrets` loader (a ConfigMap script). It exports each file as an environment variable, then `exec`s the command. Values are read once, at startup: restart the pods after changing the value of a secret. Adding a key to `secretManager.keys` needs no restart (see "Changing the list of keys").
3. The pods authenticate as the chart's ServiceAccount through Workload Identity, and are scheduled on nodes with the GKE metadata server.

Requirements:

- The cluster has the Secret Manager add-on (`gcloud container clusters update <cluster> --enable-secret-manager`) and Workload Identity.
- The ServiceAccount's principal, `principal://iam.googleapis.com/projects/<project number>/locations/global/workloadIdentityPools/<project>.svc.id.goog/subject/ns/<namespace>/sa/<service account>`, has `roles/secretmanager.secretAccessor` on the secrets.
- Every deployment and worker sets an explicit `command`, which the loader wraps.
- One-off commands need the loader too: `kubectl exec deploy/<name> -- /opt/rehive/bin/with-secrets python manage.py ...`. `rdeploy manage` and `rdeploy shell` from 0.5.0 handle this from the Deployment's `rehive.com/entrypoint` annotation.

`secretManager` and `envFromSecret` can both be on; values from Secret Manager win. When moving a service over, turn `envFromSecret` off in the same release so a key missing from Secret Manager fails at startup instead of being filled in from the old Secret.

### Changing the list of keys

A pod either gets every key in its release or does not start. The `SecretProviderClass` the pods mount is named `<release>-secret-manager-<hash>`, and the hash changes with the project, location, prefix or keys. A new pod can therefore never mount an older list.

- **Before the rollout**, a `pre-install,pre-upgrade,pre-rollback` hook creates the class, so the migration Job and the new pods find it. If it is missing, the pod stays in `ContainerCreating` and the kubelet retries the mount.
- **During the rollout**, the previous class stays in place, so an old pod that is rescheduled can still mount it.
- **After a successful upgrade**, a `post-upgrade` hook deletes the classes of earlier revisions. After a failed one they stay until the next upgrade that succeeds. `helm rollback` creates the class of the revision it returns to.
- **On uninstall**, a `post-delete` hook deletes the current class. A class left by a failed upgrade, or by a release that has since turned `secretManager` off, stays behind. It holds secret names, never values.

Things to know:

- Use `--wait` or `--atomic` (Flux waits by default). Without them, Helm deletes the previous class as soon as the new manifests are applied, and an old pod rescheduled after that cannot start.
- Don't use `--no-hooks`: the class would not be created.
- During a rollback, the class of the revision being left is not deleted, so its pods keep working until they are replaced.
- Finding the old classes uses Helm's `lookup`, so whoever deploys needs permission to list `secretproviderclasses`. `helm template` has no cluster to look in and does not render those deletions.
- Hook objects are listed by `helm get hooks`, not `helm get manifest`.
- The chart also renders `<release>-secret-manager`, with the same list and no hash. Its pods don't mount that one; it is there for revisions made with chart 1.6.0 or older. Don't use it in new manifests: it can change after the pods that mount it have started.
- The loader ConfigMap has a fixed name. Helm applies it before the Deployments, so new pods always get the right one, but an old pod rescheduled during a release that changes `mountPath` or `loaderPath` gets the new script and may not find its secrets. Change those two only when needed, in a release of their own.

## Deploying with Flux

Flux's helm-controller runs Helm with a timeout (5 minutes in our setup), rolls back on failure, and with `spec.test.enable: true` runs `helm test` after each install and upgrade. For services deployed this way:

```yaml
deployment:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
migrations:
  enabled: true
```

`maxUnavailable: 0` keeps every old pod serving until a new one is ready, so a release that never becomes ready (and is rolled back) costs no capacity. The chart's default (`25%`/`25%`) is unchanged so existing releases render the same.

### Migrations

With `migrations.enabled`, the chart renders a Job `<release>-migrations` as a Helm hook:

- `helm.sh/hook: pre-upgrade,post-install`, weight `0`, deleted before the next run and on success. A failed Job (and its pod's logs) stays until the next release.
- `backoffLimit: 0`, `restartPolicy: Never`, `activeDeadlineSeconds: 240`. A failed or timed-out migration fails the release; on an upgrade that happens before any resource changes, so the old pods keep serving and Flux's rollback has nothing to undo.
- The pod uses the web pod's image, ServiceAccount, node selector, tolerations, security contexts, env, envFrom, volumes and mounts (shared helpers, so they can't drift), and the command is wrapped by the `with-secrets` loader like the web command. Resources default to `deployment.resources`.

Caveats:

- **pre-upgrade runs against the previous release's resources.** The loader ConfigMap and the ServiceAccount are ordinary release resources, so on an upgrade the hook uses the versions already in the cluster. The SecretProviderClass is not: it is created before the migration Job, so a key added in the same release is there. It does not work when the same release turns `secretManager` on (the ConfigMap doesn't exist yet, so the pod never starts and the Job times out), changes `secretManager.mountPath` or `loaderPath` (the old script doesn't match), or changes the ServiceAccount's Workload Identity. Ship such a change in a release with migrations that don't depend on it, then migrate in the next one.
- **post-install runs after the release is ready.** Helm waits for the Deployment before running post-install hooks, so on a first install the web pods start against an unmigrated database, and their readiness probe must pass without migrations or the install times out before the migrations run.
- Migrations run while the old pods are still serving, so they must be backward compatible with the running code.

## Release Job

With `releaseJob.enabled`, the chart renders an optional Job `<release>-release` that runs after each install, upgrade and rollback, with its own ServiceAccount and secrets. Use it for release tasks that must happen in step with the deploy.

```yaml
releaseJob:
  enabled: true
  image:
    repository: example/release-task   # defaults to image.repository
    tag: "1.2.3"                       # required
  command: [release-task]
  args: [--environment, staging]
  secretManager:
    enabled: true
    environment: staging
    keys: [RELEASE_TOKEN]
```

How it runs:

- `helm.sh/hook: post-install,post-upgrade,post-rollback`, weight `10` (after the migrations hook on install). Helm runs it once the release's resources are applied and, with `--wait`, ready.
- `backoffLimit: 0`, `restartPolicy: Never`, `activeDeadlineSeconds: 600`. A failed or timed-out run fails the Helm operation, so `--atomic` or Flux remediation rolls the release back. Helm also stops waiting at its own timeout (Flux: `spec.timeout`), which fails the release the same way, so keep the task well under it.
- `helm.sh/hook-delete-policy: before-hook-creation`: the last run's Job and pod stay until the next run, so its logs can be read. A post-rollback run replaces the Job of the upgrade that failed.
- On a rollback, Helm runs the hooks of the revision it rolls back to, so the Job runs with that revision's image tag and settings, and does not run at all if that revision had it off.

Isolation from the web and worker pods:

- It runs as its own ServiceAccount, `<release>-release` by default. The ServiceAccount, and the SecretProviderClass and loader ConfigMap below, are ordinary release resources, not hooks, so they exist before the post-* hooks run on install, upgrade and rollback. The token is not mounted in the pod unless `releaseJob.serviceAccount.automountToken` is on; Workload Identity and the Secret Manager add-on don't need it.
- It gets none of the web pods' env, envFrom, plugin variables, credentials or Secret Manager volumes, only `VERSION` (the Job's image tag), `HOME` and `releaseJob.env`.
- With `releaseJob.secretManager.enabled` it gets its own `SecretProviderClass` (`<release>-release-secret-manager`) and `with-secrets` loader ConfigMap (`<release>-release-with-secrets`). The class name has no hash: the Job only starts after Helm has applied the class. Both are mounted only into the Job and work as described in "Secrets from Google Secret Manager". Secrets are named `<environment>--<release>-release--<KEY>` by default, so they don't share the web pods' `<environment>--<release>--` prefix. Grant `roles/secretmanager.secretAccessor` on them to the Job's ServiceAccount principal (`.../subject/ns/<namespace>/sa/<release>-release`) only; that grant is what keeps the web pods from reading them.

Security: by default the pod runs as non-root UID/GID 1000 with the `RuntimeDefault` seccomp profile, without privilege escalation, with all capabilities dropped and a read-only root filesystem. `/tmp` and `HOME` (`releaseJob.homePath`) are emptyDirs. The image must run as a non-root user; change `releaseJob.podSecurityContext.runAsUser` (or set it to `null` to use the image's numeric `USER`) if it isn't 1000.

## Compatibility check

Before publishing, check that existing values files render the same as the last published version:

```console
make login-gcloud
python scripts/compat_check.py --base 1.4.0 ../*/etc/helm/*/values.yaml
```

It needs PyYAML and ignores the `helm.sh/chart` label; any other difference fails. `tests/rehive-service/secret-manager-values.yaml` exercises the Secret Manager path:

`tests/rehive-service/flux-values.yaml` adds migrations and the Flux rollout strategy, and `tests/rehive-service/release-job-values.yaml` the release Job with its own secrets:

```console
helm lint rehive-service -f tests/rehive-service/secret-manager-values.yaml
helm lint rehive-service -f tests/rehive-service/flux-values.yaml
helm lint rehive-service -f tests/rehive-service/release-job-values.yaml
```

`tests/rehive-service/test_secret_manager.py` lints the chart with each of these files and checks the `SecretProviderClass` names and hooks (needs pytest and PyYAML):

```console
pytest tests/rehive-service
```

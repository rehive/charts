"""Render checks for the SecretProviderClass the pods mount.

Needs helm, pytest and PyYAML. Run from the repo root:

    pytest tests/rehive-service

Deleting classes left by earlier revisions uses `lookup`, which returns
nothing without a cluster, so it is not covered here.
"""
import pathlib
import subprocess

import pytest
import yaml

HERE = pathlib.Path(__file__).resolve().parent
CHART = HERE.parent.parent / "rehive-service"
KEYS = ["SECRET_KEY", "SENTRY_DSN"]


def helm(*args):
    out = subprocess.run(["helm", *args], capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    return out.stdout


def render(values, *sets, release="example"):
    args = [a for s in sets for a in ("--set", s)]
    out = helm("template", release, str(CHART), "-f", str(HERE / values), *args)
    return [d for d in yaml.safe_load_all(out) if d]


def hooks(doc):
    return doc["metadata"].get("annotations", {}).get("helm.sh/hook", "").split(",")


def classes(docs):
    return [d for d in docs if d["kind"] == "SecretProviderClass"]


def pod_class(docs):
    """The class the pods mount (exactly one is created before an upgrade)."""
    [found] = [d for d in classes(docs) if "pre-upgrade" in hooks(d)]
    return found


def listed_keys(cls):
    return [s["path"] for s in yaml.safe_load(cls["spec"]["parameters"]["secrets"])]


def mounted(docs):
    """{workload name: class its pod mounts} for Deployments and Jobs."""
    out = {}
    for d in docs:
        if d["kind"] not in ("Deployment", "Job"):
            continue
        for v in d["spec"]["template"]["spec"].get("volumes", []):
            if "csi" in v:
                out[d["metadata"]["name"]] = v["csi"]["volumeAttributes"]["secretProviderClass"]
    return out


@pytest.mark.parametrize("values", sorted(p.name for p in HERE.glob("*.yaml")))
@pytest.mark.parametrize("sets", [(), ("secretManager.enabled=false",), ("migrations.enabled=false",)])
def test_lint(values, sets):
    helm("lint", str(CHART), "-f", str(HERE / values), *[a for s in sets for a in ("--set", s)])


def test_all_pods_mount_the_same_class():
    docs = render("flux-values.yaml")
    name = pod_class(docs)["metadata"]["name"]
    assert mounted(docs) == {"example": name, "worker-general": name, "example-migrations": name}
    assert listed_keys(pod_class(docs)) == KEYS


def test_without_migrations():
    docs = render("flux-values.yaml", "migrations.enabled=false")
    name = pod_class(docs)["metadata"]["name"]
    assert mounted(docs) == {"example": name, "worker-general": name}


def test_secret_manager_off():
    docs = render("flux-values.yaml", "secretManager.enabled=false")
    assert classes(docs) == []
    assert mounted(docs) == {}


@pytest.mark.parametrize("change", [
    "secretManager.keys={SECRET_KEY,SENTRY_DSN,NEW_KEY}",
    "secretManager.keys={SECRET_KEY}",
    "secretManager.project=other-project",
    "secretManager.location=other-region",
    "secretManager.prefix=other--",
    "secretManager.environment=production",
])
def test_changed_list_gets_a_new_class(change):
    before, after = render("flux-values.yaml"), render("flux-values.yaml", change)
    assert pod_class(before)["spec"] != pod_class(after)["spec"]
    assert pod_class(before)["metadata"]["name"] != pod_class(after)["metadata"]["name"]
    assert set(mounted(after).values()) == {pod_class(after)["metadata"]["name"]}


def test_other_changes_keep_the_class():
    before = render("flux-values.yaml")
    after = render("flux-values.yaml", "image.tag=def456", "deployment.replicaCount=5")
    assert pod_class(before) == pod_class(after)


def test_class_is_created_before_the_migration_job():
    docs = render("flux-values.yaml")
    [job] = [d for d in docs if d["kind"] == "Job"]
    cls = pod_class(docs)
    # pre-install and pre-rollback too, so it is there for every new pod.
    assert set(hooks(cls)) == {"pre-install", "pre-upgrade", "pre-rollback"}
    weight = lambda d: int(d["metadata"]["annotations"]["helm.sh/hook-weight"])
    assert weight(cls) < weight(job)
    # Kept after the hook succeeds: the running pods need it.
    assert cls["metadata"]["annotations"]["helm.sh/hook-delete-policy"] == "before-hook-creation"


def test_class_is_deleted_on_uninstall():
    docs = render("flux-values.yaml")
    [cleanup] = [d for d in classes(docs) if hooks(d) == ["post-delete"]]
    assert cleanup["metadata"]["name"] == pod_class(docs)["metadata"]["name"]
    assert cleanup["metadata"]["annotations"]["helm.sh/hook-delete-policy"] == "before-hook-creation,hook-succeeded"


def test_stable_name_is_an_ordinary_resource():
    docs = render("flux-values.yaml")
    [stable] = [d for d in classes(docs) if hooks(d) == [""]]
    assert stable["metadata"]["name"] == "example-secret-manager"
    assert stable["spec"] == pod_class(docs)["spec"]


def test_release_job_keeps_its_own_class():
    docs = render("release-job-values.yaml")
    assert mounted(docs)["example-release"] == "example-release-secret-manager"
    [own] = [d for d in classes(docs) if d["metadata"]["name"] == "example-release-secret-manager"]
    assert hooks(own) == [""]
    assert "rehive.com/hashed-secret-class" not in own["metadata"]["labels"]


def test_name_length_at_helms_release_limit():
    assert len(pod_class(render("flux-values.yaml", release="a" * 53))["metadata"]["name"]) == 77

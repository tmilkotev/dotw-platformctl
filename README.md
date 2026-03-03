# platformctl Repo

This repository contains platformctl, a reusable platform lifecycle controller for bootstrapping and operating Kubernetes and OpenShift lab environments on top of Vagrant-provisioned infrastructure.

The goal is to provide consistent, reproducible platform environments with deterministic bootstrap, component management, and operational inspection.

platformctl operates after infrastructure provisioning and manages the platform and component layers.

---

## Requirements

* Python 3.10+
* Vagrant 2.x
* VirtualBox 6.x or 7.x
* kubectl
* argocd CLI

Verify installation:

```bash
python3 --version
vagrant --version
kubectl version --client
argocd version --client
```

## Repository Structure

```bash
platformctl/
│
├── src/
│   └── platformctl/
│       ├── core/        # domain model, lab registry, and execution result types
│       ├── workspace/   # lab discovery, configuration loading, and validation
│       ├── actions/     # user-facing lifecycle operations (list, status, bootstrap, deploy, health)
│       ├── execution/   # execution engine for sequential and concurrent lifecycle steps
│       ├── platforms/   # platform bootstrap and validation logic (kubernetes, openshift)
│       ├── components/  # platform component lifecycle management (networking providers, gitops controller)
│       ├── adapters/    # integrations with external systems (vagrant, ssh, kubectl, argocd)
│       └── util/        # shared helpers (logging, retry, concurrency utilities)
└── schemas/             # lab configuration schema definitions
```

## Workplace layout

platformctl discovers labs automatically from its parent directory.
Expected layout:

```bash
workspace/
│
├── platformctl/
│
├── k8s-multinode-lab/
│   ├── vagrant/
│   └── labs/
│       └── lab.yaml
│
└── openshift-lab/
    ├── vagrant/
    └── labs/
        └── lab.yaml
```

## Commands

List labs:

```bash
platformctl lab list
```

Check lab status:

```bash
platformctl lab <lab-name> status
```

Bootstrap platform:

```bash
platformctl lab <lab-name> bootstrap
```

Deploy platform components via GitOps:

```bash
platformctl lab <lab-name> deploy
```

Run platform health checks:

```bash
platformctl lab <lab-name> health
```

## Notes

* platformctl does not provision infrastructure.
* Infrastructure must be provisioned via Vagrant.
* platformctl manages platform and component lifecycle.
* platformctl integrates with ArgoCD for GitOps deployment.
* Networking providers are configured per lab.
* Each lab is independent.

# Project: Learn Kubernetes & OpenShift with a Link Shortener

## Overview

Build a tiny **link shortener** and deploy it step by step: first with plain Docker, then on a local Kubernetes cluster, and finally on OpenShift. The app is small enough to write in an afternoon. It still has enough moving parts to touch almost every core Kubernetes concept and the main OpenShift-specific ones.

## Goals

- Understand the core Kubernetes objects by writing their YAML yourself.
- Learn how to deploy, expose, configure, persist, update, and scale an app.
- Learn what OpenShift adds and changes on top of Kubernetes.

**Non-goals:** production hardening, Helm/Kustomize (until the end), service meshes, CI/CD pipelines.

---

## The Application

| Component | Description |
|---|---|
| `api` | Python (Flask/FastAPI) or Node service |
| `redis` | Stores links and hit counters (Postgres works too) |
| `cleanup` *(optional)* | Nightly job that deletes expired links |

### API endpoints

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/shorten` | Accepts `{"url": "..."}` and returns a short code |
| `GET` | `/<code>` | Redirects to the original URL and increments its hit count |
| `GET` | `/stats` | Returns link count and total hits |
| `GET` | `/healthz` | Liveness check (process is up) |
| `GET` | `/readyz` | Readiness check (can reach Redis) |

### Configuration (environment variables)

| Variable | Example | Source in Kubernetes |
|---|---|---|
| `REDIS_HOST` | `redis` | ConfigMap |
| `BASE_URL` | `http://short.local` | ConfigMap |
| `REDIS_PASSWORD` | `changeme` | Secret |
| `APP_VERSION` | `v1` | Deployment env (used to show rollouts) |

---

## Suggested Repository Layout

```
shortener/
├── app/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── k8s/
│   ├── 00-namespace.yaml
│   ├── 10-redis.yaml
│   ├── 20-configmap.yaml
│   ├── 21-secret.yaml
│   ├── 30-api-deployment.yaml
│   ├── 31-api-service.yaml
│   ├── 40-ingress.yaml
│   ├── 50-cronjob.yaml
│   └── 60-hpa.yaml
├── openshift/
│   └── route.yaml
├── docker-compose.yaml
└── README.md
```

---

## Phase 0 — Prerequisites

- **Container runtime:** Docker Desktop or Podman
- **CLIs:** `kubectl`, `oc`, `kind` (or `minikube`)
- **Kubernetes cluster:** `kind create cluster --name shortener`
- **OpenShift cluster** (pick one):
  - **Red Hat Developer Sandbox**: free and hosted, with nothing to install *(recommended)*
  - **OpenShift Local (CRC)**: runs locally and needs about 9 GB of RAM, 4 CPUs, and patience

## Phase 1 — Build and Run Locally

1. Write the API and test it with `curl`.
2. Write a `Dockerfile`. Run as a **non-root user** from the start; this pays off on OpenShift.
3. Run the API and Redis together with `docker-compose`.

**Done when:** `curl -X POST localhost:8080/shorten` works, and the short link redirects.

---

## Phase 2 — Kubernetes Fundamentals

Write every manifest by hand. Apply each one with `kubectl apply -f`, then inspect it with `kubectl get`, `describe`, and `logs`.

| Step | Task | Concepts | Verify |
|---|---|---|---|
| 2.1 | Load your image into kind (`kind load docker-image`) | Images, registries | `docker exec` into the node and list images |
| 2.2 | Create a `shortener-dev` namespace | **Namespace** | `kubectl get ns` |
| 2.3 | Deploy the API with 3 replicas | **Pod**, **Deployment**, ReplicaSet | Delete a pod and watch it come back |
| 2.4 | Deploy Redis and a Service for it | **Service** (ClusterIP), cluster DNS | `kubectl exec` into the API and ping `redis` |
| 2.5 | Expose the API | **Service** (NodePort) / **Ingress** | Open the app in a browser |
| 2.6 | Move settings out of the code | **ConfigMap**, **Secret** | Change a value, restart, and see the effect |
| 2.7 | Add probes for `/healthz` and `/readyz` | **Liveness / readiness probes** | Stop Redis and watch pods go NotReady |

**Done when:** the full app runs on kind, and you can explain what each object does.

## Phase 3 — Kubernetes Operations

| Step | Task | Concepts | Verify |
|---|---|---|---|
| 3.1 | Keep links after Redis restarts | **PersistentVolumeClaim**, **StatefulSet** | Delete the Redis pod; your links remain |
| 3.2 | Ship v2 (change `APP_VERSION`) | Rolling update | `kubectl rollout status` |
| 3.3 | Roll back v2 | Rollout history | `kubectl rollout undo` |
| 3.4 | Add the nightly cleanup job | **CronJob**, **Job** | Trigger it manually with `kubectl create job --from=cronjob/...` |
| 3.5 | Set CPU/memory requests and limits | Resource management, QoS | `kubectl describe pod` |
| 3.6 | Autoscale under load | **HorizontalPodAutoscaler**, metrics-server | Generate load with `hey` and watch replicas grow |
| 3.7 | Copy the app into a `shortener-prod` namespace | Namespaces, **RBAC** basics | Create a read-only ServiceAccount and test it |

**Done when:** you can update, roll back, scale, and recover the app without downtime.

---

## Phase 4 — OpenShift

Deploy the same app on OpenShift, then learn the differences.

| Step | Task | OpenShift concept | Kubernetes equivalent |
|---|---|---|---|
| 4.1 | `oc new-project shortener` | **Project** | Namespace with extra policy |
| 4.2 | Apply your existing manifests | Mostly compatible | — |
| 4.3 | Fix anything that assumes root | **Security Context Constraints (SCC)**; containers run as a random UID | PodSecurity |
| 4.4 | `oc expose svc/api` | **Route** | Ingress |
| 4.5 | `oc new-app python~https://github.com/<you>/shortener --context-dir=app` | **Source-to-Image (S2I)**, **BuildConfig** | External CI that builds images |
| 4.6 | Push a commit and rebuild | **ImageStream**, build triggers | — |
| 4.7 | Explore the Developer → Topology view | **Web console** | Dashboard / Lens |

**Done when:** the app runs on OpenShift, built from Git with S2I, and is reachable through a Route.

---

## Stretch Goals

- Package the manifests with **Kustomize** (dev/prod overlays), then with **Helm**.
- Add a **NetworkPolicy** so that only the API can reach Redis.
- Add Prometheus metrics (`/metrics`) and view them in the OpenShift monitoring stack.
- Use **GitOps** with Argo CD (OpenShift GitOps).
- Replace Redis with Postgres installed through an **Operator** (OperatorHub).

---

## Command Cheat Sheet

```bash
# Inspect
kubectl get all -n shortener-dev
kubectl describe pod <name>
kubectl logs -f deploy/api
kubectl exec -it deploy/api -- sh

# Change
kubectl apply -f k8s/
kubectl scale deploy/api --replicas=5
kubectl set env deploy/api APP_VERSION=v2
kubectl rollout status deploy/api
kubectl rollout undo deploy/api

# Debug
kubectl get events --sort-by=.lastTimestamp
kubectl port-forward svc/api 8080:80

# OpenShift
oc login ...
oc new-project shortener
oc new-app python~<git-url> --context-dir=app
oc expose svc/api
oc get route
oc start-build api --follow
```

---

## Progress Checklist

- [ ] Phase 0 — Tools installed, clusters available
- [ ] Phase 1 — App runs in Docker Compose
- [ ] Phase 2 — App runs on kind with hand-written manifests
- [ ] Phase 3 — Persistence, rollouts, CronJob, HPA, RBAC
- [ ] Phase 4 — App runs on OpenShift via S2I and a Route
- [ ] Stretch goals

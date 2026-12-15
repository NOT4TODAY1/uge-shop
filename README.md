# UGE Shop – TP3 DevSecOps

## 1. Overview

UGE Shop is a Flask application providing:
- User registration with securely hashed passwords.
- Product search using SQLite.
- A payment proxy using an external API token.
- A health endpoint for Kubernetes monitoring.

## 2. Requirements

- Python 3.14+
- Docker
- Kubernetes (Docker Desktop)
- kubectl

## 3. Dependencies

Dependencies are defined in requirements.txt.
The requirements.lock file contains pinned dependencies and hashes.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## 4. Security Configuration

The application requires a Flask secret key.

Generate one locally:

```bash
export FLASK_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

Payment credentials are provided separately through runtime configuration.

Never commit real secrets to Git.

## 5. Docker

Build the image:

```bash
docker build -t uge-shop:secure .
```

Run the container:

```bash
docker run -d \
  --name uge-shop-test \
  -p 127.0.0.1:5000:5000 \
  -e FLASK_SECRET_KEY="$FLASK_SECRET_KEY" \
  uge-shop:secure
```

Check container health:

```bash
docker ps
docker inspect uge-shop-test
```

## 6. Docker Hub

The secured image is published as:

not4today/uge-shop

The Kubernetes deployment uses an immutable image digest.

## 7. Kubernetes Deployment

Apply the Kubernetes manifests:

```bash
kubectl apply -f k8s/storage.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/network-policy.yaml
```

Check deployment status:

```bash
kubectl get pods,svc,pvc -n uge-shop
kubectl rollout status deployment/uge-shop -n uge-shop
```

## 8. Application Testing

Forward the Kubernetes service:

```bash
kubectl port-forward -n uge-shop service/uge-shop 8080:80
```

In another terminal:

```bash
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/products
```

Expected health response:

```json
{"status":"healthy"}
```

## 9. Security Measures

- Pinned Python base image using SHA-256 digest.
- Hash-verified Python dependencies.
- Non-root container execution.
- Gunicorn production WSGI server.
- Read-only container root filesystem.
- Dropped Linux capabilities.
- Kubernetes resource requests and limits.
- Kubernetes security context and seccomp profile.
- Persistent SQLite storage.
- Kubernetes NetworkPolicy.
- Kubernetes health probes.
- Runtime secret management.

## 10. Security Validation

The project includes security validation evidence for:

- Dependency vulnerability auditing using pip-audit.
- Dockerfile linting using Hadolint.
- Docker and Kubernetes configuration analysis using Checkov.
- Application security checks.
- Kubernetes deployment and persistence tests.

Evidence is stored in ~/tp3/evidence/.

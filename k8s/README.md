# InstaBroker Kubernetes Deployment

This directory contains Kubernetes manifests and deployment scripts for the InstaBroker application.

## 📋 Prerequisites

- Kubernetes cluster (v1.20+)
- kubectl configured to access your cluster
- NGINX Ingress Controller (for ingress)
- cert-manager (optional, for SSL certificates)
- Metrics Server (for HPA)

## 🚀 Quick Deployment

### Automated Deployment (GitHub Actions)

The application automatically deploys when you push to the main branch. The workflow:

1. Builds Docker images
2. Pushes to GitHub Container Registry
3. Deploys to Kubernetes cluster

**Required Secrets:**
- `KUBE_CONFIG`: Base64 encoded kubeconfig file

### Manual Deployment

```bash
# Set image versions (optional)
export BACKEND_IMAGE="ghcr.io/founder-surya/instabroker/backend:latest"
export UI_IMAGE="ghcr.io/founder-surya/instabroker/ui:latest"

# Deploy to Kubernetes
./deploy-k8s.sh
```

## 📁 Kubernetes Manifests

### Core Resources

- **`namespace.yaml`**: Creates the `instabroker` namespace
- **`configmap.yaml`**: Application configuration
- **`secrets.yaml`**: Sensitive configuration (template)

### Backend Service

- **`backend-deployment.yaml`**: Backend API deployment (3 replicas)
- **`backend-service.yaml`**: Backend service (ClusterIP)

### Frontend Service

- **`ui-deployment.yaml`**: React UI deployment (2 replicas)
- **`ui-service.yaml`**: UI service (ClusterIP)

### Networking & Scaling

- **`ingress.yaml`**: Ingress controller configuration
- **`hpa.yaml`**: Horizontal Pod Autoscaler for both services

## 🔧 Configuration

### Environment Variables

Update `configmap.yaml` for application configuration:

```yaml
data:
  FLASK_ENV: "production"
  FLASK_APP: "app_hybrid.py"
  USE_FIREBASE: "false"
  VITE_API_URL: "http://instabroker-backend-service:5001"
```

### Secrets

Update `secrets.yaml` with your secrets (base64 encoded):

```bash
# Example: Encode a secret
echo -n "your-secret-value" | base64
```

### Domain Configuration

Update `ingress.yaml` with your domain:

```yaml
spec:
  tls:
  - hosts:
    - your-domain.com
  rules:
  - host: your-domain.com
```

## 📊 Monitoring & Scaling

### Horizontal Pod Autoscaler

- **Backend**: 2-10 replicas (CPU: 70%, Memory: 80%)
- **UI**: 2-8 replicas (CPU: 70%, Memory: 80%)

### Resource Limits

**Backend per pod:**
- Requests: 128Mi memory, 100m CPU
- Limits: 512Mi memory, 500m CPU

**UI per pod:**
- Requests: 64Mi memory, 50m CPU
- Limits: 256Mi memory, 200m CPU

## 🌐 Access Patterns

### Production Access

```
https://your-domain.com/          # Frontend UI
https://your-domain.com/api/      # Backend API
https://your-domain.com/health    # Health check
```

### Development Access (Port Forwarding)

```bash
# Frontend
kubectl port-forward -n instabroker svc/instabroker-ui-service 3000:80

# Backend
kubectl port-forward -n instabroker svc/instabroker-backend-service 5001:5001
```

## 🔍 Troubleshooting

### Check Pod Status

```bash
kubectl get pods -n instabroker
kubectl describe pod <pod-name> -n instabroker
kubectl logs <pod-name> -n instabroker
```

### Check Services

```bash
kubectl get services -n instabroker
kubectl describe service <service-name> -n instabroker
```

### Check Ingress

```bash
kubectl get ingress -n instabroker
kubectl describe ingress instabroker-ingress -n instabroker
```

### Common Issues

1. **Pods not starting**: Check resource limits and node capacity
2. **Ingress not working**: Verify NGINX ingress controller is installed
3. **HPA not scaling**: Ensure metrics-server is running
4. **SSL issues**: Check cert-manager configuration

## 🧹 Cleanup

Remove all InstaBroker resources:

```bash
./cleanup-k8s.sh
```

## 🔐 Security Considerations

1. **Secrets**: Never commit actual secrets to git
2. **RBAC**: Configure appropriate service accounts
3. **Network Policies**: Implement pod-to-pod communication rules
4. **SSL/TLS**: Use cert-manager for automatic certificate management

## 📈 Production Recommendations

1. **Persistent Storage**: Add PVC for database persistence
2. **Monitoring**: Deploy Prometheus + Grafana
3. **Logging**: Set up centralized logging (ELK stack)
4. **Backup**: Implement regular database backups
5. **Security Scanning**: Use tools like Falco or Twistlock

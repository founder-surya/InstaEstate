#!/bin/bash

# InstaBroker Kubernetes Deployment Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_status() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Configuration
NAMESPACE="instabroker"
BACKEND_IMAGE=${BACKEND_IMAGE:-"ghcr.io/founder-surya/instabroker/backend:latest"}
UI_IMAGE=${UI_IMAGE:-"ghcr.io/founder-surya/instabroker/ui:latest"}

print_status "Deploying InstaBroker to Kubernetes..."
print_status "Backend Image: $BACKEND_IMAGE"
print_status "UI Image: $UI_IMAGE"

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    print_error "kubectl is not installed. Please install kubectl first."
    exit 1
fi

# Check if cluster is accessible
if ! kubectl cluster-info &> /dev/null; then
    print_error "Cannot connect to Kubernetes cluster. Please check your kubeconfig."
    exit 1
fi

print_success "Kubernetes cluster is accessible"

# Export environment variables for envsubst
export BACKEND_IMAGE
export UI_IMAGE

# Apply Kubernetes manifests
print_status "Applying Kubernetes manifests..."

print_status "Creating namespace..."
envsubst < k8s/namespace.yaml | kubectl apply -f -

print_status "Applying ConfigMap..."
envsubst < k8s/configmap.yaml | kubectl apply -f -

print_status "Applying Secrets..."
envsubst < k8s/secrets.yaml | kubectl apply -f -

print_status "Deploying backend..."
envsubst < k8s/backend-deployment.yaml | kubectl apply -f -
envsubst < k8s/backend-service.yaml | kubectl apply -f -

print_status "Deploying UI..."
envsubst < k8s/ui-deployment.yaml | kubectl apply -f -
envsubst < k8s/ui-service.yaml | kubectl apply -f -

print_status "Applying Ingress..."
envsubst < k8s/ingress.yaml | kubectl apply -f -

print_status "Applying HPA (Horizontal Pod Autoscaler)..."
envsubst < k8s/hpa.yaml | kubectl apply -f -

# Wait for deployments to be ready
print_status "Waiting for backend deployment to be ready..."
kubectl rollout status deployment/instabroker-backend -n $NAMESPACE --timeout=300s

print_status "Waiting for UI deployment to be ready..."
kubectl rollout status deployment/instabroker-ui -n $NAMESPACE --timeout=300s

# Show deployment status
print_success "Deployment completed successfully!"
echo ""
print_status "Deployment Status:"
kubectl get pods -n $NAMESPACE
echo ""
print_status "Services:"
kubectl get services -n $NAMESPACE
echo ""
print_status "Ingress:"
kubectl get ingress -n $NAMESPACE

# Get external access information
print_status "Access Information:"
INGRESS_IP=$(kubectl get ingress instabroker-ingress -n $NAMESPACE -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "Pending")
if [ "$INGRESS_IP" != "Pending" ] && [ "$INGRESS_IP" != "" ]; then
    echo "External IP: $INGRESS_IP"
    echo "Access your application at: http://$INGRESS_IP"
else
    print_warning "External IP is pending. Check ingress controller setup."
    echo "You can access the application using port-forwarding:"
    echo "kubectl port-forward -n $NAMESPACE svc/instabroker-ui-service 3000:80"
    echo "kubectl port-forward -n $NAMESPACE svc/instabroker-backend-service 5001:5001"
fi

print_success "InstaBroker deployment completed!"

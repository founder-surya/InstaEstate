#!/bin/bash

# InstaBroker Kubernetes Cleanup Script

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

NAMESPACE="instabroker"

print_warning "This will remove all InstaBroker resources from Kubernetes cluster!"
read -p "Are you sure you want to continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    print_status "Cleanup cancelled."
    exit 0
fi

print_status "Cleaning up InstaBroker deployment..."

# Delete all resources in the namespace
print_status "Deleting HPA..."
kubectl delete -f k8s/hpa.yaml --ignore-not-found=true

print_status "Deleting Ingress..."
kubectl delete -f k8s/ingress.yaml --ignore-not-found=true

print_status "Deleting Services..."
kubectl delete -f k8s/ui-service.yaml --ignore-not-found=true
kubectl delete -f k8s/backend-service.yaml --ignore-not-found=true

print_status "Deleting Deployments..."
kubectl delete -f k8s/ui-deployment.yaml --ignore-not-found=true
kubectl delete -f k8s/backend-deployment.yaml --ignore-not-found=true

print_status "Deleting ConfigMap and Secrets..."
kubectl delete -f k8s/secrets.yaml --ignore-not-found=true
kubectl delete -f k8s/configmap.yaml --ignore-not-found=true

print_status "Deleting Namespace..."
kubectl delete -f k8s/namespace.yaml --ignore-not-found=true

print_success "InstaBroker cleanup completed!"

#!/bin/bash

# ContentForge AWS Deployment Script
# This script builds and deploys the application to AWS ECS

set -e

# Configuration
AWS_REGION="${AWS_REGION:-us-east-1}"
AWS_ACCOUNT_ID="${AWS_ACCOUNT_ID:-}"
ECR_REPO_BACKEND="${ECR_REPO_BACKEND:-contentforge-backend}"
ECR_REPO_FRONTEND="${ECR_REPO_FRONTEND:-contentforge-frontend}"
CLUSTER_NAME="${CLUSTER_NAME:-contentforge-cluster}"
SERVICE_BACKEND="${SERVICE_BACKEND:-contentforge-backend-service}"
SERVICE_FRONTEND="${SERVICE_FRONTEND:-contentforge-frontend-service}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

echo_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

echo_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    echo_info "Checking prerequisites..."
    
    if ! command -v aws &> /dev/null; then
        echo_error "AWS CLI is not installed. Please install it first."
        exit 1
    fi
    
    if ! command -v docker &> /dev/null; then
        echo_error "Docker is not installed. Please install it first."
        exit 1
    fi
    
    if [ -z "$AWS_ACCOUNT_ID" ]; then
        AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
        if [ -z "$AWS_ACCOUNT_ID" ]; then
            echo_error "Could not determine AWS Account ID. Please set AWS_ACCOUNT_ID or configure AWS CLI."
            exit 1
        fi
    fi
    
    echo_info "Using AWS Account ID: $AWS_ACCOUNT_ID"
    echo_info "Using AWS Region: $AWS_REGION"
}

# Login to ECR
ecr_login() {
    echo_info "Logging in to Amazon ECR..."
    aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
}

# Create ECR repositories if they don't exist
create_ecr_repos() {
    echo_info "Creating ECR repositories if they don't exist..."
    
    for repo in $ECR_REPO_BACKEND $ECR_REPO_FRONTEND; do
        if ! aws ecr describe-repositories --repository-names $repo --region $AWS_REGION &> /dev/null; then
            echo_info "Creating ECR repository: $repo"
            aws ecr create-repository --repository-name $repo --region $AWS_REGION
        else
            echo_info "ECR repository $repo already exists"
        fi
    done
}

# Build and push backend image
build_backend() {
    echo_info "Building backend Docker image..."
    cd backend
    docker build -f Dockerfile.prod -t $ECR_REPO_BACKEND:latest .
    docker tag $ECR_REPO_BACKEND:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO_BACKEND:latest
    echo_info "Pushing backend image to ECR..."
    docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO_BACKEND:latest
    cd ..
}

# Build and push frontend image
build_frontend() {
    echo_info "Building frontend Docker image..."
    cd frontend
    docker build -f Dockerfile.prod -t $ECR_REPO_FRONTEND:latest .
    docker tag $ECR_REPO_FRONTEND:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO_FRONTEND:latest
    echo_info "Pushing frontend image to ECR..."
    docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO_FRONTEND:latest
    cd ..
}

# Update ECS service
update_service() {
    local service_name=$1
    local task_family=$2
    
    echo_info "Updating ECS service: $service_name"
    
    # Register new task definition
    aws ecs register-task-definition \
        --cli-input-json file://aws/ecs-task-definition-$task_family.json \
        --region $AWS_REGION
    
    # Update service
    aws ecs update-service \
        --cluster $CLUSTER_NAME \
        --service $service_name \
        --force-new-deployment \
        --region $AWS_REGION
    
    echo_info "Waiting for service to stabilize..."
    aws ecs wait services-stable \
        --cluster $CLUSTER_NAME \
        --services $service_name \
        --region $AWS_REGION
    
    echo_info "Service $service_name updated successfully!"
}

# Main deployment flow
main() {
    echo_info "Starting ContentForge deployment to AWS..."
    
    check_prerequisites
    ecr_login
    create_ecr_repos
    build_backend
    build_frontend
    
    echo_warn "Task definitions need to be updated with your AWS account details before updating services."
    echo_info "Deployment complete! Images pushed to ECR."
    echo_info "Next steps:"
    echo_info "1. Update task definitions in aws/ directory with your AWS account details"
    echo_info "2. Register task definitions: aws ecs register-task-definition --cli-input-json file://aws/ecs-task-definition-backend.json"
    echo_info "3. Create/update ECS services with the new task definitions"
}

# Run main function
main "$@"


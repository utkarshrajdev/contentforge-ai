#!/bin/bash

# AWS Resources Setup Script for ContentForge
# This script sets up all necessary AWS resources for deployment

set -e

# Configuration
AWS_REGION="${AWS_REGION:-us-east-1}"
ENVIRONMENT="${ENVIRONMENT:-production}"
STACK_NAME="contentforge-infrastructure"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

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
    
    if ! aws sts get-caller-identity &> /dev/null; then
        echo_error "AWS CLI is not configured. Please run 'aws configure' first."
        exit 1
    fi
    
    AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    echo_info "Using AWS Account ID: $AWS_ACCOUNT_ID"
    echo_info "Using AWS Region: $AWS_REGION"
}

# Create ECR repositories
create_ecr_repos() {
    echo_info "Creating ECR repositories..."
    
    for repo in contentforge-backend contentforge-frontend; do
        if aws ecr describe-repositories --repository-names $repo --region $AWS_REGION &> /dev/null; then
            echo_warn "ECR repository $repo already exists"
        else
            echo_info "Creating ECR repository: $repo"
            aws ecr create-repository \
                --repository-name $repo \
                --region $AWS_REGION \
                --image-scanning-configuration scanOnPush=true \
                --encryption-configuration encryptionType=AES256
        fi
    done
}

# Create CloudFormation stack
create_infrastructure() {
    echo_info "Creating infrastructure with CloudFormation..."
    
    if aws cloudformation describe-stacks --stack-name $STACK_NAME --region $AWS_REGION &> /dev/null; then
        echo_warn "Stack $STACK_NAME already exists. Updating..."
        aws cloudformation update-stack \
            --stack-name $STACK_NAME \
            --template-body file://cloudformation-infrastructure.yaml \
            --parameters ParameterKey=Environment,ParameterValue=$ENVIRONMENT \
            --region $AWS_REGION
        
        echo_info "Waiting for stack update to complete..."
        aws cloudformation wait stack-update-complete \
            --stack-name $STACK_NAME \
            --region $AWS_REGION
    else
        echo_info "Creating new stack: $STACK_NAME"
        aws cloudformation create-stack \
            --stack-name $STACK_NAME \
            --template-body file://cloudformation-infrastructure.yaml \
            --parameters ParameterKey=Environment,ParameterValue=$ENVIRONMENT \
            --capabilities CAPABILITY_IAM \
            --region $AWS_REGION
        
        echo_info "Waiting for stack creation to complete..."
        aws cloudformation wait stack-create-complete \
            --stack-name $STACK_NAME \
            --region $AWS_REGION
    fi
    
    echo_info "Infrastructure created successfully!"
}

# Create secrets (interactive)
create_secrets() {
    echo_info "Setting up secrets in AWS Secrets Manager..."
    
    # Gemini API Key
    read -p "Enter your Gemini API key (or press Enter to skip): " GEMINI_KEY
    if [ ! -z "$GEMINI_KEY" ]; then
        if aws secretsmanager describe-secret --secret-id contentforge/gemini-api-key --region $AWS_REGION &> /dev/null; then
            echo_warn "Secret contentforge/gemini-api-key already exists. Updating..."
            aws secretsmanager update-secret \
                --secret-id contentforge/gemini-api-key \
                --secret-string "$GEMINI_KEY" \
                --region $AWS_REGION
        else
            echo_info "Creating secret: contentforge/gemini-api-key"
            aws secretsmanager create-secret \
                --name contentforge/gemini-api-key \
                --secret-string "$GEMINI_KEY" \
                --region $AWS_REGION
        fi
    fi
    
    # Secret Key for JWT
    SECRET_KEY=$(openssl rand -hex 32)
    if aws secretsmanager describe-secret --secret-id contentforge/secret-key --region $AWS_REGION &> /dev/null; then
        echo_warn "Secret contentforge/secret-key already exists"
    else
        echo_info "Creating secret: contentforge/secret-key"
        aws secretsmanager create-secret \
            --name contentforge/secret-key \
            --secret-string "$SECRET_KEY" \
            --region $AWS_REGION
    fi
    
    # AI Provider
    if aws secretsmanager describe-secret --secret-id contentforge/ai-provider --region $AWS_REGION &> /dev/null; then
        echo_warn "Secret contentforge/ai-provider already exists"
    else
        echo_info "Creating secret: contentforge/ai-provider"
        aws secretsmanager create-secret \
            --name contentforge/ai-provider \
            --secret-string "gemini" \
            --region $AWS_REGION
    fi
    
    echo_warn "Note: You'll need to create database-url and redis-url secrets separately if using RDS/ElastiCache"
}

# Create IAM roles
create_iam_roles() {
    echo_info "Creating IAM roles..."
    
    # Task Execution Role
    if aws iam get-role --role-name ecsTaskExecutionRole &> /dev/null; then
        echo_warn "IAM role ecsTaskExecutionRole already exists"
    else
        echo_info "Creating IAM role: ecsTaskExecutionRole"
        cat > /tmp/task-execution-trust-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ecs-tasks.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF
        
        aws iam create-role \
            --role-name ecsTaskExecutionRole \
            --assume-role-policy-document file:///tmp/task-execution-trust-policy.json
        
        aws iam attach-role-policy \
            --role-name ecsTaskExecutionRole \
            --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
    fi
    
    # Task Role
    if aws iam get-role --role-name ecsTaskRole &> /dev/null; then
        echo_warn "IAM role ecsTaskRole already exists"
    else
        echo_info "Creating IAM role: ecsTaskRole"
        aws iam create-role \
            --role-name ecsTaskRole \
            --assume-role-policy-document file:///tmp/task-execution-trust-policy.json
        
        aws iam attach-role-policy \
            --role-name ecsTaskRole \
            --policy-arn arn:aws:iam::aws:policy/SecretsManagerReadWrite
    fi
    
    rm -f /tmp/task-execution-trust-policy.json
}

# Main function
main() {
    echo_info "Starting AWS resources setup for ContentForge..."
    
    check_prerequisites
    create_ecr_repos
    create_iam_roles
    create_infrastructure
    create_secrets
    
    echo_info ""
    echo_info "✅ AWS resources setup complete!"
    echo_info ""
    echo_info "Next steps:"
    echo_info "1. Update task definitions in aws/ directory with your AWS account details"
    echo_info "2. Build and push Docker images: ./aws/deploy.sh"
    echo_info "3. Register task definitions and create ECS services"
    echo_info "4. See aws/DEPLOYMENT.md for detailed deployment instructions"
}

# Run main function
main "$@"


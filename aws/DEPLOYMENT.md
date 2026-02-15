# AWS Deployment Guide for ContentForge

This guide walks you through deploying ContentForge to AWS using ECS Fargate.

## Prerequisites

1. **AWS Account** with appropriate permissions
2. **AWS CLI** installed and configured
3. **Docker** installed locally
4. **jq** installed (for JSON processing)
5. **Domain name** (optional, for custom domain)

## Architecture Overview

- **Compute**: AWS ECS Fargate (serverless containers)
- **Container Registry**: Amazon ECR
- **Load Balancing**: Application Load Balancer (ALB)
- **Database**: Amazon RDS PostgreSQL (optional)
- **Cache**: Amazon ElastiCache Redis (optional)
- **Secrets**: AWS Secrets Manager
- **Logging**: Amazon CloudWatch Logs
- **Networking**: VPC with public/private subnets

## Step 1: Set Up AWS Infrastructure

### 1.1 Create VPC and Networking

```bash
# Deploy CloudFormation stack for infrastructure
aws cloudformation create-stack \
  --stack-name contentforge-infrastructure \
  --template-body file://aws/cloudformation-infrastructure.yaml \
  --parameters ParameterKey=Environment,ParameterValue=production \
  --region us-east-1

# Wait for stack creation
aws cloudformation wait stack-create-complete \
  --stack-name contentforge-infrastructure \
  --region us-east-1
```

### 1.2 Create ECR Repositories

```bash
# Create backend repository
aws ecr create-repository \
  --repository-name contentforge-backend \
  --region us-east-1

# Create frontend repository
aws ecr create-repository \
  --repository-name contentforge-frontend \
  --region us-east-1
```

### 1.3 Set Up Secrets in AWS Secrets Manager

```bash
# Store Gemini API key
aws secretsmanager create-secret \
  --name contentforge/gemini-api-key \
  --secret-string "your-gemini-api-key-here" \
  --region us-east-1

# Store database URL (if using RDS)
aws secretsmanager create-secret \
  --name contentforge/database-url \
  --secret-string "postgresql://user:pass@rds-endpoint:5432/contentforge" \
  --region us-east-1

# Store Redis URL (if using ElastiCache)
aws secretsmanager create-secret \
  --name contentforge/redis-url \
  --secret-string "redis://elasticache-endpoint:6379/0" \
  --region us-east-1

# Store secret key for JWT
aws secretsmanager create-secret \
  --name contentforge/secret-key \
  --secret-string "$(openssl rand -hex 32)" \
  --region us-east-1

# Store AI provider preference
aws secretsmanager create-secret \
  --name contentforge/ai-provider \
  --secret-string "gemini" \
  --region us-east-1
```

## Step 2: Create IAM Roles

### 2.1 ECS Task Execution Role

```bash
# Create trust policy
cat > task-execution-trust-policy.json <<EOF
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

# Create role
aws iam create-role \
  --role-name ecsTaskExecutionRole \
  --assume-role-policy-document file://task-execution-trust-policy.json

# Attach managed policy
aws iam attach-role-policy \
  --role-name ecsTaskExecutionRole \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
```

### 2.2 ECS Task Role (for application permissions)

```bash
# Create role
aws iam create-role \
  --role-name ecsTaskRole \
  --assume-role-policy-document file://task-execution-trust-policy.json

# Add permissions for Secrets Manager
aws iam attach-role-policy \
  --role-name ecsTaskRole \
  --policy-arn arn:aws:iam::aws:policy/SecretsManagerReadWrite
```

## Step 3: Update Task Definitions

Edit the task definition files in `aws/` directory:

1. **ecs-task-definition-backend.json**:
   - Replace `YOUR_ACCOUNT_ID` with your AWS account ID
   - Replace `REGION` with your AWS region
   - Update ECR repository URLs
   - Update secret ARNs

2. **ecs-task-definition-frontend.json**:
   - Replace `YOUR_ACCOUNT_ID` with your AWS account ID
   - Replace `REGION` with your AWS region
   - Update ECR repository URLs
   - Set `VITE_API_URL` to your backend API URL

## Step 4: Build and Push Docker Images

### Option A: Using the Deployment Script

```bash
# Set environment variables
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Run deployment script
./aws/deploy.sh
```

### Option B: Manual Deployment

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  $AWS_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

# Build and push backend
cd backend
docker build -f Dockerfile.prod -t contentforge-backend:latest .
docker tag contentforge-backend:latest \
  $AWS_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/contentforge-backend:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/contentforge-backend:latest

# Build and push frontend
cd ../frontend
docker build -f Dockerfile.prod -t contentforge-frontend:latest .
docker tag contentforge-frontend:latest \
  $AWS_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/contentforge-frontend:latest
docker push $AWS_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/contentforge-frontend:latest
```

## Step 5: Register Task Definitions

```bash
# Register backend task definition
aws ecs register-task-definition \
  --cli-input-json file://aws/ecs-task-definition-backend.json \
  --region us-east-1

# Register frontend task definition
aws ecs register-task-definition \
  --cli-input-json file://aws/ecs-task-definition-frontend.json \
  --region us-east-1
```

## Step 6: Create ECS Services

### 6.1 Create Application Load Balancer

```bash
# Get VPC and subnet IDs from CloudFormation outputs
VPC_ID=$(aws cloudformation describe-stacks \
  --stack-name contentforge-infrastructure \
  --query 'Stacks[0].Outputs[?OutputKey==`VPCId`].OutputValue' \
  --output text)

SUBNET1=$(aws cloudformation describe-stacks \
  --stack-name contentforge-infrastructure \
  --query 'Stacks[0].Outputs[?OutputKey==`PublicSubnet1Id`].OutputValue' \
  --output text)

SUBNET2=$(aws cloudformation describe-stacks \
  --stack-name contentforge-infrastructure \
  --query 'Stacks[0].Outputs[?OutputKey==`PublicSubnet2Id`].OutputValue' \
  --output text)

SG_ID=$(aws cloudformation describe-stacks \
  --stack-name contentforge-infrastructure \
  --query 'Stacks[0].Outputs[?OutputKey==`ALBSecurityGroupId`].OutputValue' \
  --output text)

# Create load balancer
aws elbv2 create-load-balancer \
  --name contentforge-alb \
  --subnets $SUBNET1 $SUBNET2 \
  --security-groups $SG_ID \
  --region us-east-1
```

### 6.2 Create Target Groups

```bash
# Backend target group
aws elbv2 create-target-group \
  --name contentforge-backend-tg \
  --protocol HTTP \
  --port 8000 \
  --vpc-id $VPC_ID \
  --health-check-path /health \
  --region us-east-1

# Frontend target group
aws elbv2 create-target-group \
  --name contentforge-frontend-tg \
  --protocol HTTP \
  --port 80 \
  --vpc-id $VPC_ID \
  --health-check-path / \
  --region us-east-1
```

### 6.3 Create ECS Services

```bash
# Get cluster name and security group
CLUSTER_NAME=$(aws cloudformation describe-stacks \
  --stack-name contentforge-infrastructure \
  --query 'Stacks[0].Outputs[?OutputKey==`ECSClusterName`].OutputValue' \
  --output text)

ECS_SG=$(aws cloudformation describe-stacks \
  --stack-name contentforge-infrastructure \
  --query 'Stacks[0].Outputs[?OutputKey==`ECSSecurityGroupId`].OutputValue' \
  --output text)

# Get subnet IDs
PRIVATE_SUBNET1=$(aws cloudformation describe-stacks \
  --stack-name contentforge-infrastructure \
  --query 'Stacks[0].Outputs[?OutputKey==`PrivateSubnet1Id`].OutputValue' \
  --output text)

PRIVATE_SUBNET2=$(aws cloudformation describe-stacks \
  --stack-name contentforge-infrastructure \
  --query 'Stacks[0].Outputs[?OutputKey==`PrivateSubnet2Id`].OutputValue' \
  --output text)

# Create backend service
aws ecs create-service \
  --cluster $CLUSTER_NAME \
  --service-name contentforge-backend-service \
  --task-definition contentforge-backend \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNET1,$PRIVATE_SUBNET2],securityGroups=[$ECS_SG],assignPublicIp=DISABLED}" \
  --load-balancers targetGroupArn=<BACKEND_TARGET_GROUP_ARN>,containerName=contentforge-backend,containerPort=8000 \
  --region us-east-1

# Create frontend service
aws ecs create-service \
  --cluster $CLUSTER_NAME \
  --service-name contentforge-frontend-service \
  --task-definition contentforge-frontend \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNET1,$PRIVATE_SUBNET2],securityGroups=[$ECS_SG],assignPublicIp=DISABLED}" \
  --load-balancers targetGroupArn=<FRONTEND_TARGET_GROUP_ARN>,containerName=contentforge-frontend,containerPort=80 \
  --region us-east-1
```

## Step 7: Configure Load Balancer Listeners

```bash
# Get ALB ARN
ALB_ARN=$(aws elbv2 describe-load-balancers \
  --names contentforge-alb \
  --query 'LoadBalancers[0].LoadBalancerArn' \
  --output text)

# Get target group ARNs
BACKEND_TG_ARN=$(aws elbv2 describe-target-groups \
  --names contentforge-backend-tg \
  --query 'TargetGroups[0].TargetGroupArn' \
  --output text)

FRONTEND_TG_ARN=$(aws elbv2 describe-target-groups \
  --names contentforge-frontend-tg \
  --query 'TargetGroups[0].TargetGroupArn' \
  --output text)

# Create listener rules
aws elbv2 create-listener \
  --load-balancer-arn $ALB_ARN \
  --protocol HTTP \
  --port 80 \
  --default-actions Type=forward,TargetGroupArn=$FRONTEND_TG_ARN \
  --region us-east-1

# Add rule for /api/* to backend
aws elbv2 create-rule \
  --listener-arn <LISTENER_ARN> \
  --priority 100 \
  --conditions Field=path-pattern,Values='/api/*' \
  --actions Type=forward,TargetGroupArn=$BACKEND_TG_ARN \
  --region us-east-1
```

## Step 8: Set Up CI/CD (Optional)

1. Add AWS credentials to GitHub Secrets:
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`

2. Push to main branch to trigger automatic deployment

## Step 9: Verify Deployment

```bash
# Get ALB DNS name
ALB_DNS=$(aws elbv2 describe-load-balancers \
  --names contentforge-alb \
  --query 'LoadBalancers[0].DNSName' \
  --output text)

# Test backend health
curl http://$ALB_DNS/api/v1/health

# Test frontend
curl http://$ALB_DNS
```

## Monitoring and Logs

```bash
# View backend logs
aws logs tail /ecs/contentforge-backend --follow

# View frontend logs
aws logs tail /ecs/contentforge-frontend --follow

# View ECS service status
aws ecs describe-services \
  --cluster $CLUSTER_NAME \
  --services contentforge-backend-service contentforge-frontend-service
```

## Cost Optimization Tips

1. **Use Fargate Spot** for non-production environments
2. **Right-size containers** - adjust CPU/memory based on usage
3. **Enable auto-scaling** based on CPU/memory metrics
4. **Use CloudWatch alarms** to monitor costs
5. **Schedule scaling** for predictable traffic patterns

## Troubleshooting

### Service won't start
- Check CloudWatch logs for errors
- Verify secrets are accessible
- Check security group rules
- Verify task definition is correct

### Can't connect to database
- Verify RDS security group allows ECS security group
- Check database endpoint in secrets
- Verify VPC configuration

### Images not pulling
- Check ECR repository permissions
- Verify task execution role has ECR permissions
- Check image tags are correct

## Next Steps

1. Set up custom domain with Route 53
2. Configure SSL certificate with ACM
3. Set up auto-scaling policies
4. Configure CloudWatch alarms
5. Set up backup strategy for RDS
6. Configure CloudFront CDN for frontend

---

For more details, see AWS ECS documentation: https://docs.aws.amazon.com/ecs/


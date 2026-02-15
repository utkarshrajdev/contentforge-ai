# AWS Deployment Files

This directory contains all files necessary for deploying ContentForge to AWS.

## Files Overview

### Infrastructure
- **cloudformation-infrastructure.yaml** - CloudFormation template for VPC, ECS cluster, security groups, and networking

### ECS Configuration
- **ecs-task-definition-backend.json** - ECS task definition for backend service
- **ecs-task-definition-frontend.json** - ECS task definition for frontend service

### Scripts
- **setup-aws-resources.sh** - Automated script to set up AWS resources (ECR, IAM roles, CloudFormation stack, secrets)
- **deploy.sh** - Build and deploy Docker images to ECR

### Documentation
- **DEPLOYMENT.md** - Comprehensive step-by-step deployment guide

## Quick Start

1. **Set up AWS resources:**
   ```bash
   ./aws/setup-aws-resources.sh
   ```

2. **Update task definitions:**
   - Edit `ecs-task-definition-backend.json` and `ecs-task-definition-frontend.json`
   - Replace `YOUR_ACCOUNT_ID`, `REGION`, and update ECR repository URLs

3. **Deploy:**
   ```bash
   ./aws/deploy.sh
   ```

4. **Follow detailed guide:**
   See `DEPLOYMENT.md` for complete instructions

## Prerequisites

- AWS CLI installed and configured
- Docker installed
- jq installed (for JSON processing)
- Appropriate AWS permissions

## Architecture

```
Internet
   │
   ▼
Application Load Balancer
   │
   ├─── Frontend (ECS Fargate) ──► CloudWatch Logs
   │
   └─── Backend (ECS Fargate) ──► CloudWatch Logs
            │
            ├──► RDS PostgreSQL (optional)
            ├──► ElastiCache Redis (optional)
            └──► Secrets Manager
```

## Cost Estimation

**Minimum setup (2 services, 1 task each):**
- ECS Fargate: ~$30-50/month
- ALB: ~$20/month
- CloudWatch Logs: ~$5/month
- Data transfer: Variable
- **Total: ~$55-75/month**

**With RDS and ElastiCache:**
- Add ~$15-30/month for RDS (db.t3.micro)
- Add ~$15/month for ElastiCache (cache.t3.micro)
- **Total: ~$85-120/month**

## Security Notes

- All secrets are stored in AWS Secrets Manager
- ECS tasks run in private subnets
- Security groups restrict access
- IAM roles follow least privilege principle
- Container images are scanned on push to ECR

## Monitoring

- CloudWatch Logs for application logs
- CloudWatch Metrics for ECS service metrics
- ALB access logs for request monitoring
- Set up CloudWatch alarms for critical metrics

## Support

For issues or questions:
1. Check `DEPLOYMENT.md` for troubleshooting
2. Review AWS CloudWatch logs
3. Verify IAM permissions
4. Check security group rules


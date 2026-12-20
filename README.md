# CatsAndDogs 🐾

A Cloud-Native multi-service application (Frontend & Backend) featuring automated GHCR image building with GitHub Actions and GitOps continuous deployment using FluxCD on Kubernetes.

基于 Kubernetes 与 FluxCD 构建的企业级云原生 GitOps 微服务示例项目，支持 GitHub Actions 多镜像语义化打包与自动同步部署。

---

## 🏗️ Architecture & Tech Stack (架构与技术栈)

- **Microservices**: Frontend & Backend services (`catsanddogs`)
- **Container Registry**: GitHub Container Registry (GHCR)
- **CI/CD Pipeline**: GitHub Actions (`docker/metadata-action`, `docker/build-push-action`, Trunk-Based PR Workflows)
- **GitOps Operators**: 
  - **FluxCD**: (`source-controller`, `kustomize-controller`) - Cluster infrastructure & source reconciliation
  - **ArgoCD**: Core GitOps Continuous Delivery & Application Lifecycle Manager
- **Ingress & API Gateway**: Nginx Ingress Controller (with eBPF & TLS Backend Passthrough Annotations)
- **Container Network Interface (CNI)**: Cilium (eBPF-based Datapath)
- **Container Orchestration**: Kubernetes (K8s / K3s)

---

## 🚀 Key Features (核心特性)

- **Automated Image Tagging**: Supports Semantic Versioning (`v*`), Commit SHA, and `latest` tags.
- **GitOps Continuous Deployment**: Declarative Kubernetes manifests automated via FluxCD.
- **Microservices Isolation**: Structured separation of application code, K8s manifests, and Helm values.

---

## 📁 Repository Structure (目录结构)

```text
catsanddogs/
├── .github/
│   └── workflows/             # GitHub Actions CI/CD 自动化工作流
│
├── backend/                   # 后端服务源码及 Dockerfile
├── frontend/                  # 前端服务源码及 Dockerfile
│
├── terraform/                 # Infrastructure as Code (IaC)
│   ├── bootstrap/             # Terraform 初始基础设施及远程 State 存储
│   ├── environments/          # 多环境基础设施配置及 State 隔离
│   ├── modules/               # 可复用的 Terraform 资源模块
│   ├── scripts/              # Terraform 相关辅助脚本
│   ├── iam.tf                 # 身份认证与访问权限管理 (RAM/IAM)
│   └── .gitignore             # Terraform 本地状态及敏感文件排除规则
│
├── scripts/                   # 适合跨 Terraform、K8s、Helm 的通用工具(Python/Bash)
│
├── k8s/                       # Kubernetes 原生部署清单
│   ├── 01-postgres.yaml       # PostgreSQL 数据库部署
│   ├── 02-backend.yaml        # 后端服务部署
│   ├── 03-frontend.yaml       # 前端服务部署
│   ├── flux-system/           # FluxCD 自动生成的同步配置
│   └── values/                # Helm Values 等非 Manifest 配置文件
│
├── helm/                      # Helm Charts 及应用参数化部署配置
├── argocd/                    # Argo CD GitOps 应用及同步配置
│
├── .gitignore                 # 项目全局 Git 忽略规则
└── README.md                  # 项目说明及部署指南

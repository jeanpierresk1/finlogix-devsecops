# finlogix-devsecops

FinLogix Austral SpA - Plataforma segura en AWS con CloudFormation y GitHub Actions.

- `backend/`  LogixPay-API (Flask, Docker no-root): `/health`, `/api/v1/auth/login`, `/api/v1/liquidaciones`
- `frontend/` LogixPortal (Nginx no-root)
- `infra/template.yaml` VPC 10.20.0.0/16 Multi-AZ, ALB, 2 nodos, Secrets Manager, S3 cifrado/versionado, CloudTrail
- `.github/workflows/devsecops.yml` Pipeline con 3 Security Gates (Gitleaks, cfn-lint + Checkov, Trivy) y despliegue

Ninguna credencial vive en el codigo: los secretos los genera y guarda AWS Secrets Manager.

"""Production environment of the twin on AWS, in eu-central-1."""

from drawio import (COMPUTE, DATABASE, INK, MANAGEMENT, ML, NETWORK, SECURITY,
                    STORAGE, Diagram)

d = Diagram("Производствена среда")
d.text("Цифров двойник на авариите – производствена среда в AWS", 40, 10, 1600, 50,
       30, True)
d.text("eu-central-1 (Франкфурт) · CloudFront · ECS Fargate · RDS PostgreSQL + PostGIS"
       " · Amazon Bedrock", 40, 54, 1600, 30, 17, color="#5A6B86")

# Frames
d.box("Извън AWS", 40, 160, 250, 1440, stroke="#8A9BB8", dashed=True, bold=False)
d.group("AWS Cloud", "group_aws_cloud_alt", 330, 110, 2160, 1530, INK)
d.group("Регион eu-central-1 (Франкфурт)", "group_region", 370, 160, 2080, 1440,
        "#00A4A6", color="#147EBA", dashed=True)
d.box("Edge услуги", 410, 220, 340, 690, stroke="#8A9BB8", dashed=True, bold=False)
d.group("VPC 10.0.0.0/16 · две зони на достъпност (eu-central-1a, 1b)",
        "group_vpc2", 790, 250, 1210, 990, NETWORK, color="#5A6B86")
d.group("Публични подмрежи<br>10.0.1.0/24 · 10.0.2.0/24", "group_security_group",
        820, 340, 260, 870, "#7AA116", "#F2F6E8", "#248814")
d.group("Частни подмрежи (приложение)<br>10.0.11.0/24 · 10.0.12.0/24",
        "group_security_group", 1110, 340, 510, 870, "#00A4A6", "#E6F6F7", "#147EBA")
d.group("Частни подмрежи (данни)<br>10.0.21.0/24 · 10.0.22.0/24",
        "group_security_group", 1650, 340, 330, 870, "#00A4A6", "#E6F6F7", "#147EBA")
d.box("Amazon ECS · Fargate", 1140, 420, 450, 760, stroke=COMPUTE, dashed=True,
      bold=False)
d.box("Регионални услуги", 2040, 220, 380, 1360, stroke="#8A9BB8", dashed=True,
      bold=False)

# Outside AWS
users = d.icon("<b>Потребители</b><br>браузър, ГИС клиенти", "users", 150, 540, INK,
               resource=False)
sources = d.icon("<b>Източници</b><br>toplo.bg · Open-Meteo<br>Sofiaplan · Wayback · OSM",
                 "internet_alt2", 150, 950, INK, resource=False)
developer = d.icon("<b>Разработчик · CI</b><br>Terraform, Docker", "client", 150,
                   1300, INK, resource=False)

# Edge
route53 = d.icon("<b>Amazon Route 53</b><br>DNS", "route_53", 450, 280, NETWORK,
                 label="right")
d.icon("<b>AWS Certificate<br>Manager</b> · TLS", "certificate_manager_3", 620, 420,
       SECURITY)
cloudfront = d.icon("<b>Amazon CloudFront</b> + AWS WAF", "cloudfront", 450, 540,
                    NETWORK, label="top")
web = d.icon("<b>Amazon S3</b><br>уеб интерфейс", "s3", 450, 780, STORAGE,
             label="right")

# VPC
alb = d.icon("<b>Application Load<br>Balancer</b> · HTTPS 443", "application_load_balancer",
             914, 540, NETWORK, resource=False)
nat = d.icon("<b>NAT Gateway</b><br>и Internet Gateway", "nat_gateway", 914, 950, NETWORK, resource=False)
api = d.icon("<b>twin-api</b> · FastAPI<br>2 задачи · :8000", "ecs_service", 1420, 540,
             COMPUTE, resource=False)
ogc = d.icon("<b>ogc</b> · pygeoapi<br>2 задачи · :80", "ecs_service", 1420, 700, COMPUTE,
             resource=False)
tasks = d.icon("<b>Планирани задачи</b><br>collect_job на 15 мин<br>"
               "harmonise · model · plan нощно", "ecs_task", 1420, 950, COMPUTE,
               resource=False, label="top")
rds = d.icon("<b>Amazon RDS</b><br>PostgreSQL 17 + PostGIS<br>Multi-AZ · бекъпи 14 дни",
             "rds", 1700, 540, DATABASE, label="right")
endpoint = d.icon("<b>S3 gateway<br>endpoint</b>", "endpoints", 1840, 971, NETWORK,
                  resource=False)

# Regional services
bedrock = d.icon("<b>Amazon Bedrock</b><br>Claude Sonnet 5.5<br>EU inference profile",
                 "bedrock", 2080, 280, ML, label="right")
d.icon("<b>AWS Secrets Manager</b><br>парола на базата", "secrets_manager", 2080, 470,
       SECURITY, label="right")
d.icon("<b>Amazon CloudWatch</b><br>логове, метрики, аларми", "cloudwatch_2", 2080, 660,
       MANAGEMENT, label="right")
data = d.icon("<b>Amazon S3</b><br>сурови данни, модели", "s3", 2080, 971, STORAGE,
              label="right")
scheduler = d.icon("<b>EventBridge Scheduler</b><br>график на задачите", "eventbridge",
                   2080, 1120, MANAGEMENT, label="right")
ecr = d.icon("<b>Amazon ECR</b><br>образи на задачите", "ecr", 2080, 1300, COMPUTE,
             label="right")
d.icon("<b>AWS IAM</b><br>роли с минимални права", "identity_and_access_management",
       2080, 1470, SECURITY, label="right")
d.text("Всяка задача тегли образа си от ECR, чете тайните от Secrets Manager и пише "
       "логовете си в CloudWatch, с отделна IAM роля.", 790, 1270, 1210, 40, 14,
       color="#5A6B86")

# User traffic
d.edge(users, cloudfront, "HTTPS", exit=(1, 0.5), entry=(0, 0.5))
d.edge(users, route53, "DNS", [(186, 316)], kind="control", exit=(0.5, 0),
       entry=(0, 0.5))
d.edge(cloudfront, web, "статични файлове", exit=(0.5, 1), entry=(0.5, 0))
d.edge(cloudfront, alb, "/api/*, /ogc/*", exit=(1, 0.5), entry=(0, 0.5))
d.edge(alb, api, ":8000", exit=(1, 0.5), entry=(0, 0.5))
d.edge(alb, ogc, ":80", [(1200, 601), (1200, 736)], exit=(1, 0.85), entry=(0, 0.5))
d.edge(api, rds, ":5432", exit=(1, 0.5), entry=(0, 0.5))
d.edge(ogc, rds, ":5432", [(1722, 736)], exit=(1, 0.5), entry=(0.3, 1))
d.edge(api, bedrock, "Converse API", [(1456, 316)], kind="control", exit=(0.5, 0),
       entry=(0, 0.5))

# Scheduled tasks
d.edge(scheduler, tasks, "по график", [(1456, 1156)], kind="control", exit=(0, 0.5),
       entry=(0.5, 1))
d.edge(tasks, rds, ":5432", [(1750, 972)], exit=(1, 0.3), entry=(0.7, 1))
d.edge(tasks, endpoint, "", exit=(1, 0.8), entry=(0, 0.5))
d.edge(endpoint, data, "", exit=(1, 0.5), entry=(0, 0.5))
d.edge(tasks, nat, "изходящ HTTPS", exit=(0, 0.5), entry=(1, 0.5), kind="control")
d.edge(nat, sources, "", exit=(0, 0.5), entry=(1, 0.5), kind="control")

# Deployment
d.edge(developer, ecr, "terraform apply · docker push", exit=(1, 0.5),
       entry=(0, 0.5), kind="deploy")
d.legend(60, 1460, "контрол и изходящи")
d.save("production_infra.drawio")

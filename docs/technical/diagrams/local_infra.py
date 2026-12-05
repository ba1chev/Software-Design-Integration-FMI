"""Development environment: the twin in Docker Desktop, set up by Terraform."""

from drawio import (DATABASE, DOCKER, GREY, INK, MANAGEMENT, ML, TERRAFORM,
                    Diagram)

d = Diagram("Среда за разработка")
d.text("Цифров двойник на авариите – среда за разработка", 40, 10, 1400, 50, 30, True)
d.text("Docker Desktop · Terraform · PostGIS 17 · Ollama или Amazon Bedrock",
       40, 54, 1400, 30, 17, color="#5A6B86")

d.box("Машина на разработчика (macOS, Apple Silicon)", 40, 90, 1880, 900)
docker = d.box("Docker Desktop", 380, 340, 1340, 580, stroke=DOCKER, fill="#F4F8FF")
d.box("heating-twin-network · 10.122.0.0/16", 420, 385, 1020, 440,
      stroke="#8A9BB8", dashed=True, bold=False)

# Containers on the network of the twin
web = d.icon("<b>heating-twin-web</b> · nginx<br>уеб интерфейс, прокси към /api<br>"
             "127.0.0.1:8080", "container_1", 504, 440, DOCKER)
app = d.icon("<b>heating-twin-app</b> · FastAPI<br>Twin API, job-ове, AI асистент<br>"
             "127.0.0.1:8000", "container_1", 844, 440, DOCKER)
db = d.icon("<b>heating-twin-db</b> · PostGIS 17<br>127.0.0.1:5433",
            "rds_postgresql_instance", 1300, 440, DATABASE, resource=False)
ogc = d.icon("<b>heating-twin-ogc</b> · pygeoapi<br>OGC API – Features<br>"
             "127.0.0.1:5050", "container_1", 1300, 680, DOCKER)
volume = d.icon("<b>heating-twin-db-data</b><br>Docker том", "elastic_block_store",
                1560, 440, GREY)

# Clients and Terraform
browser = d.icon("<b>Браузър</b><br>127.0.0.1:8080", "client", 130, 440, INK,
                 resource=False)
gis = d.icon("<b>ГИС клиент</b> (QGIS)<br>127.0.0.1:5050", "client", 130, 680, INK,
             resource=False)
terraform = d.icon("<b>Terraform</b><br>environments/local/docker<br>"
                   "kreuzwerker/docker", "cloudformation", 130, 820, TERRAFORM)

# On the host, outside Docker
aws = d.icon("<b>~/.aws</b><br>само за четене", "folder", 380, 200, INK, 64,
             resource=False, label="right")
ollama = d.icon("<b>Ollama</b> · :11434<br>qwen3:14b", "sagemaker", 640, 200, ML, 64,
                label="right")
data = d.icon("<b>data/</b> в репото<br>сурови данни, модели", "folder", 1040, 200,
              INK, 64, resource=False, label="right")
collector = d.icon("<b>launchd</b> · collect_job<br>на всеки 15 мин",
                   "event_time_based", 1300, 200, MANAGEMENT, 64, resource=False,
                   label="right")

# Outside the machine
bedrock = d.icon("<b>Amazon Bedrock</b><br>Claude Sonnet 5.5<br>eu-central-1",
                 "bedrock", 2040, 200, ML)
sources = d.icon("<b>Източници</b><br>toplo.bg · Open-Meteo<br>"
                 "Sofiaplan · Wayback · OSM", "internet_alt2", 2040, 440, INK,
                 resource=False)

# Requests through the containers
d.edge(browser, web, "HTTP :8080", exit=(1, 0.5), entry=(0, 0.5))
d.edge(web, app, "/api → :8000", exit=(1, 0.5), entry=(0, 0.5))
d.edge(app, db, ":5432", exit=(1, 0.5), entry=(0, 0.5))
d.edge(gis, ogc, "HTTP :5050", exit=(1, 0.5), entry=(0, 0.5))
d.edge(ogc, db, ":5432", [(1470, 716), (1470, 501)], exit=(1, 0.5),
       entry=(1, 0.85))
d.edge(db, volume, "", kind="control", exit=(1, 0.5), entry=(0, 0.5))

# The API container and the host
d.edge(app, aws, "монтиран", [(855, 315), (412, 315)], kind="control",
       exit=(0.15, 0), entry=(0.5, 1))
d.edge(app, ollama, "host.docker.internal", [(869, 285), (672, 285)],
       exit=(0.35, 0), entry=(0.5, 1), label_at=0.3)
d.edge(app, data, "монтиран", [(902, 300), (1056, 300)], kind="control",
       exit=(0.8, 0), entry=(0.25, 1))
d.edge(app, bedrock, "AWS API (режим bedrock)", [(884, 150), (2076, 150)],
       kind="control", exit=(0.55, 0), entry=(0.5, 0))

# The collector on the host
d.edge(collector, data, "", [(1316, 280), (1088, 280)], exit=(0.25, 1),
       entry=(0.75, 1))
d.edge(collector, db, ":5433", exit=(0.75, 1), entry=(0.65, 0))
d.edge(collector, sources, "HTTPS", [(1332, 175), (1990, 175), (1990, 476)],
       kind="control", exit=(0.5, 0), entry=(0, 0.5))

d.edge(terraform, docker, "terraform apply", kind="deploy",
       exit=(1, 0.5), entry=(0, 0.8897))
d.legend(2000, 840)
d.save("local_infra.drawio")

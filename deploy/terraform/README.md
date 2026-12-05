# Terraform

The infrastructure of the twin, laid out after [terraform-kickstart](https://github.com/SeveralClouds/terraform-kickstart). Every directory under `environments/` is a root module with its own state. The resources themselves live in `modules/`. Only the local environment exists; the course project needs no cloud one.

    deploy
    ├── images
    │   └── local
    │       ├── app                     # Twin API and the jobs (Python 3.14)
    │       └── web                     # the UI built with Vite, served by nginx, /api forwarded to the API
    └── terraform
        ├── environments
        │   └── local
        │       └── docker              # Docker Desktop: everything in containers, local state
        └── modules
            ├── docker_database         # PostGIS, its volume and the network of the twin
            ├── docker_ogc              # OGC API - Features (pygeoapi)
            ├── docker_app              # Twin API, Ollama on the host or Bedrock with the host's ~/.aws
            └── docker_web              # web UI

## Containers

| Container | Port | Reaches |
|---|---|---|
| `heating-twin-db` | 127.0.0.1:5433 | |
| `heating-twin-ogc` | 127.0.0.1:5050 | `db` |
| `heating-twin-app` | 127.0.0.1:8000 | `db`; Ollama on the host or Bedrock |
| `heating-twin-web` | 127.0.0.1:8080 | `app` |

All of them are on one bridge network and find each other by their aliases. Every port is published on 127.0.0.1 only, which keeps the twin off the LAN.

## Conventions

These follow the internal Terraform best practices:

- Names use underscores and never repeat the resource type. A module's only resource of a type is named `this`.
- Variable keys go in the order `description`, `type`, `default`, `validation`.
- Root modules configure providers and backends, and modules only declare `required_providers`.
- The database password is generated and kept in the state, which therefore stays out of git.
- A shared plugin cache avoids downloading the providers once per root module: `export TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"`.

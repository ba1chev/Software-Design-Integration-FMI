# Names of the resources, the files whose change rebuilds the image, and what the assistant needs to
# reach its model with each provider
locals {
  name = "${var.name}-app"
  source_files = sort([
    for current_file in setunion(
      fileset(var.repository_path, "app/**"),
      fileset(var.repository_path, "db/**"),
      ["requirements.txt", var.dockerfile]
    ) : current_file if !strcontains(current_file, "__pycache__")
  ])
  assistant_environment = {
    ollama  = ["OLLAMA_URL=${var.ollama_url}"]
    bedrock = ["AWS_PROFILE=${var.aws_profile}", "AWS_REGION=${var.aws_region}"]
  }
}

# Image declaration (built from the repository root, rebuilt when a file it is built from changes)
resource "docker_image" "this" {
  name = "${local.name}:local"

  build {
    context    = var.repository_path
    dockerfile = var.dockerfile
  }

  triggers = {
    source_sha1 = sha1(join("", [
      for current_file in local.source_files : filesha1("${var.repository_path}/${current_file}")
    ]))
  }
}

# Container declaration (the Twin API; the jobs run in it with docker exec)
# The data directory of the repository is mounted, so the jobs read the raw data and write the models
# where the host sees them. The assistant reaches Ollama on the host through host.docker.internal, or
# Bedrock with the host's ~/.aws, mounted read-only
resource "docker_container" "this" {
  name  = local.name
  image = docker_image.this.image_id
  init  = true

  env = concat([
    "DATABASE_URL=postgresql+psycopg://${var.database_username}:${var.database_password}@db:5432/${var.database_name}",
    "ASSISTANT_PROVIDER=${var.assistant_provider}",
  ], local.assistant_environment[var.assistant_provider])

  networks_advanced {
    name    = var.network_name
    aliases = ["app"]
  }

  ports {
    internal = 8000
    external = var.published_port
    ip       = var.published_address
  }

  host {
    host = "host.docker.internal"
    ip   = "host-gateway"
  }

  volumes {
    host_path      = "${var.repository_path}/data"
    container_path = "/srv/twin/data"
  }

  dynamic "volumes" {
    for_each = var.assistant_provider == "bedrock" ? [pathexpand(var.aws_config_directory)] : []

    content {
      host_path      = volumes.value
      container_path = "/home/twin/.aws"
      read_only      = true
    }
  }

  healthcheck {
    test         = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout = 5)"]
    interval     = var.health_check_interval
    timeout      = var.health_check_timeout
    retries      = var.health_check_retries
    start_period = var.health_check_start_period
  }

  wait                  = true
  wait_timeout          = var.wait_timeout
  stop_timeout          = var.stop_timeout
  destroy_grace_seconds = var.stop_timeout

  # The database is ready before the API creates its tables and views
  depends_on = [terraform_data.database]
}

# The database container this one waits for
resource "terraform_data" "database" {
  input = var.database_container_name
}

# Names of the resources, all derived from var.name
locals {
  name = "${var.name}-ogc"
}

# Image declaration
resource "docker_image" "this" {
  name         = var.image
  keep_locally = true
}

# Container declaration (OGC API - Features over the tables and views of the twin)
# The configuration is uploaded rather than mounted, so a change to it replaces the container; it reads
# the database password from POSTGRES_PASSWORD
resource "docker_container" "this" {
  name  = local.name
  image = docker_image.this.image_id

  env = [
    "PYGEOAPI_CONFIG=/pygeoapi/local.config.yml",
    "PYGEOAPI_OPENAPI=/pygeoapi/local.openapi.yml",
    "POSTGRES_PASSWORD=${var.database_password}",
  ]

  upload {
    file    = "/pygeoapi/local.config.yml"
    content = file(var.config_file)
  }

  networks_advanced {
    name    = var.network_name
    aliases = ["ogc"]
  }

  ports {
    internal = 80
    external = var.published_port
    ip       = var.published_address
  }

  stop_timeout          = var.stop_timeout
  destroy_grace_seconds = var.stop_timeout

  # The API creates the tables and views pygeoapi reads when it starts, which pygeoapi needs to exist
  depends_on = [terraform_data.app]
}

# The API container this one waits for
resource "terraform_data" "app" {
  input = var.app_container_name
}

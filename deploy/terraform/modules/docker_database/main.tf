# Names of the resources, all derived from var.name
locals {
  name = "${var.name}-db"
}

# Network declaration (every container of the twin joins it and finds the others by their aliases)
resource "docker_network" "this" {
  name   = "${var.name}-network"
  driver = "bridge"

  ipam_config {
    subnet  = var.network_subnet
    gateway = var.network_gateway
  }
}

# Image declaration (multi-arch build of PostGIS, the official image has no arm64 variant)
resource "docker_image" "this" {
  name         = var.image
  keep_locally = true
}

# Volume declaration (survives a rebuild of the container, terraform destroy deletes it)
resource "docker_volume" "this" {
  name = "${local.name}-data"
}

# Password declaration (kept in the Terraform state, read it with terraform output)
resource "random_password" "this" {
  length  = var.password_length
  special = false
}

# Container declaration
# Published on the published address only, which keeps PostgreSQL off the LAN; the jobs on the host
# reach it there, the containers through the alias db
resource "docker_container" "this" {
  name  = local.name
  image = docker_image.this.image_id

  env = [
    "POSTGRES_DB=${var.database_name}",
    "POSTGRES_USER=${var.username}",
    "POSTGRES_PASSWORD=${random_password.this.result}",
  ]

  networks_advanced {
    name    = docker_network.this.name
    aliases = ["db"]
  }

  ports {
    internal = 5432
    external = var.published_port
    ip       = var.published_address
  }

  volumes {
    volume_name    = docker_volume.this.name
    container_path = "/var/lib/postgresql/data"
  }

  healthcheck {
    test         = ["CMD", "pg_isready", "--host", "127.0.0.1", "--username", var.username, "--dbname", var.database_name]
    interval     = var.health_check_interval
    timeout      = var.health_check_timeout
    retries      = var.health_check_retries
    start_period = var.health_check_start_period
  }

  wait                  = true
  wait_timeout          = var.wait_timeout
  stop_timeout          = var.stop_timeout
  destroy_grace_seconds = var.stop_timeout
}

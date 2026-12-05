locals {
  repository_path = abspath("${path.module}/../../../../..")
}

module "docker_database" {
  source = "../../../modules/docker_database"

  name              = var.name
  network_subnet    = var.network_subnet
  network_gateway   = var.network_gateway
  published_address = var.published_address
  published_port    = var.database_published_port
}

module "docker_ogc" {
  source = "../../../modules/docker_ogc"

  name               = var.name
  config_file        = "${local.repository_path}/pygeoapi/pygeoapi-config.yml"
  network_name       = module.docker_database.network_name
  app_container_name = module.docker_app.container_name
  database_password  = module.docker_database.password
  published_address  = var.published_address
  published_port     = var.ogc_published_port
}

module "docker_app" {
  source = "../../../modules/docker_app"

  name                    = var.name
  repository_path         = local.repository_path
  assistant_provider      = var.assistant_provider
  ollama_url              = var.ollama_url
  aws_profile             = var.aws_profile
  aws_region              = var.aws_region
  network_name            = module.docker_database.network_name
  database_container_name = module.docker_database.container_name
  database_name           = module.docker_database.database_name
  database_username       = module.docker_database.username
  database_password       = module.docker_database.password
  published_address       = var.published_address
  published_port          = var.app_published_port
}

module "docker_web" {
  source = "../../../modules/docker_web"

  name               = var.name
  repository_path    = local.repository_path
  network_name       = module.docker_database.network_name
  app_container_name = module.docker_app.container_name
  published_address  = var.published_address
  published_port     = var.web_published_port
}

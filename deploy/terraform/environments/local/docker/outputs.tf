output "web_url" {
  description = "Where the web UI is served"
  value       = module.docker_web.url
}

output "app_url" {
  description = "Where the Twin API is served, with its documentation at /docs"
  value       = module.docker_app.url
}

output "ogc_url" {
  description = "Where the OGC API - Features is served"
  value       = module.docker_ogc.url
}

output "app_container_name" {
  description = "Container the jobs run in, e.g. docker exec heating-twin-app python -m app.model_job"
  value       = module.docker_app.container_name
}

output "database_url" {
  description = "DATABASE_URL for the jobs on the host, e.g. the collector. Read it with `terraform output -raw database_url`"
  value       = "postgresql+psycopg://${module.docker_database.username}:${module.docker_database.password}@${var.published_address}:${var.database_published_port}/${module.docker_database.database_name}"
  sensitive   = true
}

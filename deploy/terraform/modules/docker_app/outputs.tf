output "url" {
  description = "Where the API is served, with its documentation at /docs"
  value       = "http://${var.published_address}:${var.published_port}"
}

output "container_name" {
  description = "Name of the API container, the jobs run in it with docker exec"
  value       = docker_container.this.name
}

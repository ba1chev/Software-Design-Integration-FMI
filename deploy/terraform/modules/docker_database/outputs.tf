output "network_name" {
  description = "Name of the network of the twin, the other containers join it"
  value       = docker_network.this.name
}

output "database_name" {
  description = "Name of the database of the twin"
  value       = var.database_name
}

output "username" {
  description = "Owner of the database of the twin"
  value       = var.username
}

output "password" {
  description = "Password of the database user"
  value       = random_password.this.result
  sensitive   = true
}

output "container_name" {
  description = "Name of the database container, a dependency of the containers that use it"
  value       = docker_container.this.name
}

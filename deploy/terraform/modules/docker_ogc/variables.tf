variable "name" {
  description = "Prefix of the name of the container"
  type        = string
}

variable "image" {
  description = "pygeoapi image the OGC API runs on"
  type        = string
  default     = "geopython/pygeoapi:0.24.0"
}

variable "config_file" {
  description = "Absolute path of the pygeoapi configuration"
  type        = string
}

variable "network_name" {
  description = "Network of the twin, the database is reached there as db"
  type        = string
}

variable "app_container_name" {
  description = "Name of the API container, which creates the tables and views, started before this one"
  type        = string
}

variable "database_password" {
  description = "Password of the database user, POSTGRES_PASSWORD in the configuration"
  type        = string
  sensitive   = true
}

variable "published_address" {
  description = "Host address the OGC API is published on, 127.0.0.1 keeps it off the LAN"
  type        = string
}

variable "published_port" {
  description = "Port the OGC API is published on"
  type        = number

  validation {
    condition     = var.published_port >= 1 && var.published_port <= 65535
    error_message = "The published port must be between 1 and 65535."
  }
}

variable "stop_timeout" {
  description = "Seconds pygeoapi gets to shut down when its container is stopped or destroyed"
  type        = number
  default     = 10
}

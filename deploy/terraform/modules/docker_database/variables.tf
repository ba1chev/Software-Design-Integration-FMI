variable "name" {
  description = "Prefix of the name of the network, volume and container"
  type        = string
}

variable "image" {
  description = "PostGIS image the database runs on"
  type        = string
  default     = "imresamu/postgis:17-3.5"
}

variable "network_subnet" {
  description = "Subnet of the network of the twin"
  type        = string

  validation {
    condition     = can(cidrhost(var.network_subnet, 0))
    error_message = "The network_subnet must be a valid IPv4 CIDR, e.g. 10.122.0.0/16."
  }
}

variable "network_gateway" {
  description = "Gateway of the network of the twin"
  type        = string
}

variable "database_name" {
  description = "Name of the database of the twin"
  type        = string
  default     = "twin"
}

variable "username" {
  description = "Owner of the database of the twin"
  type        = string
  default     = "twin"
}

variable "password_length" {
  description = "Length of the password of the database user"
  type        = number
  default     = 32
}

variable "published_address" {
  description = "Host address PostgreSQL is published on, 127.0.0.1 keeps it off the LAN"
  type        = string
}

variable "published_port" {
  description = "Port PostgreSQL is published on, the containers still connect to 5432"
  type        = number

  validation {
    condition     = var.published_port >= 1 && var.published_port <= 65535
    error_message = "The published port must be between 1 and 65535."
  }
}

variable "health_check_interval" {
  description = "Time between two health checks of the container"
  type        = string
  default     = "2s"
}

variable "health_check_timeout" {
  description = "Time one health check of the container may take"
  type        = string
  default     = "5s"
}

variable "health_check_retries" {
  description = "Failed health checks in a row after which the container is unhealthy"
  type        = number
  default     = 3
}

variable "health_check_start_period" {
  description = "Time PostgreSQL gets to start before failed health checks count"
  type        = string
  default     = "1m"
}

variable "wait_timeout" {
  description = "Seconds Terraform waits for the container to become healthy"
  type        = number
  default     = 120
}

variable "stop_timeout" {
  description = "Seconds PostgreSQL gets to shut down when its container is stopped or destroyed"
  type        = number
  default     = 30
}

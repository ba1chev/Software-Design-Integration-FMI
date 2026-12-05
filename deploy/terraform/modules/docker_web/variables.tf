variable "name" {
  description = "Prefix of the name of the image and container"
  type        = string
}

variable "repository_path" {
  description = "Absolute path of the repository root, the context the image is built from"
  type        = string
}

variable "dockerfile" {
  description = "Dockerfile of the image, relative to repository_path"
  type        = string
  default     = "deploy/images/local/web/Dockerfile"
}

variable "network_name" {
  description = "Network of the twin, the API is reached there as app"
  type        = string
}

variable "app_container_name" {
  description = "Name of the API container, started before this one"
  type        = string
}

variable "published_address" {
  description = "Host address the UI is published on, 127.0.0.1 keeps it off the LAN"
  type        = string
}

variable "published_port" {
  description = "Port the UI is published on"
  type        = number

  validation {
    condition     = var.published_port >= 1 && var.published_port <= 65535
    error_message = "The published port must be between 1 and 65535."
  }
}

variable "stop_timeout" {
  description = "Seconds nginx gets to shut down when its container is stopped or destroyed"
  type        = number
  default     = 10
}

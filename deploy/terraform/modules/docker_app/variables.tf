# General variables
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
  default     = "deploy/images/local/app/Dockerfile"
}

# Assistant variables (Ollama on the host, or Bedrock with the AWS credentials of the host)
variable "assistant_provider" {
  description = "Model the assistant runs on, ASSISTANT_PROVIDER, ollama or bedrock"
  type        = string
}

variable "ollama_url" {
  description = "URL of the Ollama server on the host, as the container reaches it, used with ollama"
  type        = string
}

variable "aws_config_directory" {
  description = "Directory of the host's AWS configuration and credentials, mounted read-only with bedrock"
  type        = string
  default     = "~/.aws"
}

variable "aws_profile" {
  description = "Profile in aws_config_directory the assistant calls Bedrock with, AWS_PROFILE"
  type        = string
}

variable "aws_region" {
  description = "Region the assistant calls Bedrock in, AWS_REGION"
  type        = string
}

# Network and container variables
variable "network_name" {
  description = "Network of the twin, the database is reached there as db"
  type        = string
}

variable "published_address" {
  description = "Host address the API is published on, 127.0.0.1 keeps it off the LAN"
  type        = string
}

variable "published_port" {
  description = "Port the API is published on"
  type        = number

  validation {
    condition     = var.published_port >= 1 && var.published_port <= 65535
    error_message = "The published port must be between 1 and 65535."
  }
}

variable "health_check_interval" {
  description = "Time between two health checks of the container"
  type        = string
  default     = "5s"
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
  description = "Time the API gets to start before failed health checks count"
  type        = string
  default     = "1m"
}

variable "wait_timeout" {
  description = "Seconds Terraform waits for the container to become healthy"
  type        = number
  default     = 120
}

variable "stop_timeout" {
  description = "Seconds the API gets to finish its requests when its container is stopped or destroyed"
  type        = number
  default     = 10
}

# Database variables (outputs of the docker_database module)
variable "database_container_name" {
  description = "Name of the database container, started before this one"
  type        = string
}

variable "database_name" {
  description = "Name of the database of the twin"
  type        = string
}

variable "database_username" {
  description = "Owner of the database of the twin"
  type        = string
}

variable "database_password" {
  description = "Password of the database user"
  type        = string
  sensitive   = true
}

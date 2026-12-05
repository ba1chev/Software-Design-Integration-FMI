# General variables
variable "docker_context" {
  description = "Docker context the provider talks to, Docker Desktop on a Mac has no /var/run/docker.sock"
  type        = string
  default     = "desktop-linux"
}

variable "name" {
  description = "Prefix of the name of every network, image, volume and container"
  type        = string
  default     = "heating-twin"
}

variable "published_address" {
  description = "Host address every port is published on, 127.0.0.1 keeps them off the LAN"
  type        = string
  default     = "127.0.0.1"

  validation {
    condition     = can(cidrhost("${var.published_address}/32", 0))
    error_message = "The published address must be an IPv4 address, e.g. 127.0.0.1."
  }
}

# Network variables
variable "network_subnet" {
  description = "Subnet of the network of the twin"
  type        = string
  default     = "10.122.0.0/16"
}

variable "network_gateway" {
  description = "Gateway of the network of the twin"
  type        = string
  default     = "10.122.0.1"
}

# Assistant variables
variable "assistant_provider" {
  description = "Model the assistant runs on, ollama on the host or Claude on Bedrock with the host's ~/.aws"
  type        = string
  default     = "ollama"

  validation {
    condition     = contains(["ollama", "bedrock"], var.assistant_provider)
    error_message = "The assistant provider must be ollama or bedrock."
  }
}

variable "ollama_url" {
  description = "URL of the Ollama server on the host, as the API container reaches it, used with ollama"
  type        = string
  default     = "http://host.docker.internal:11434"
}

variable "aws_profile" {
  description = "Profile in the host's ~/.aws the assistant calls Bedrock with, used with bedrock"
  type        = string
  default     = "default"
}

variable "aws_region" {
  description = "Region the assistant calls Bedrock in, used with bedrock, the eu. inference profiles need an EU region"
  type        = string
  default     = "eu-central-1"
}

# Published ports
variable "database_published_port" {
  description = "Port PostgreSQL is published on, 5433 avoids a clash with a local PostgreSQL"
  type        = number
  default     = 5433
}

variable "ogc_published_port" {
  description = "Port the OGC API - Features is published on"
  type        = number
  default     = 5050
}

variable "app_published_port" {
  description = "Port the Twin API is published on"
  type        = number
  default     = 8000
}

variable "web_published_port" {
  description = "Port the web UI is published on"
  type        = number
  default     = 8080
}

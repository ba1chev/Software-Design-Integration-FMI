output "url" {
  description = "Where the OGC API is served"
  value       = "http://${var.published_address}:${var.published_port}"
}

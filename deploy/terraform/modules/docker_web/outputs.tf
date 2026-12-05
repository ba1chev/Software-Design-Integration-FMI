output "url" {
  description = "Where the UI is served"
  value       = "http://${var.published_address}:${var.published_port}"
}

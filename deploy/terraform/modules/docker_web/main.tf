# Names of the resources and the files whose change rebuilds the image
locals {
  name = "${var.name}-web"
  source_files = sort([
    for current_file in setunion(
      fileset(var.repository_path, "web/src/**"),
      fileset(var.repository_path, "web/public/**"),
      fileset(var.repository_path, "deploy/images/local/web/**"),
      ["web/index.html", "web/package.json", "web/package-lock.json", "web/vite.config.ts", "web/tsconfig.json"]
    ) : current_file
  ])
}

# Image declaration (the UI built with Vite and served by nginx, rebuilt when a source changes)
resource "docker_image" "this" {
  name = "${local.name}:local"

  build {
    context    = var.repository_path
    dockerfile = var.dockerfile
  }

  triggers = {
    source_sha1 = sha1(join("", [
      for current_file in local.source_files : filesha1("${var.repository_path}/${current_file}")
    ]))
  }
}

# Container declaration
# nginx forwards /api to the alias app, which it resolves when it starts, so the API container exists
# before this one
resource "docker_container" "this" {
  name  = local.name
  image = docker_image.this.image_id

  networks_advanced {
    name = var.network_name
  }

  ports {
    internal = 80
    external = var.published_port
    ip       = var.published_address
  }

  stop_timeout          = var.stop_timeout
  destroy_grace_seconds = var.stop_timeout

  depends_on = [terraform_data.app]
}

# The API container this one forwards to
resource "terraform_data" "app" {
  input = var.app_container_name
}

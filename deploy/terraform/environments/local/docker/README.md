# local/docker

The local environment on Docker Desktop: PostGIS, the OGC API, the Twin API and the web UI, each in its own container on one network. The assistant runs on Ollama on the host, or on Claude in Bedrock with `assistant_provider = "bedrock"`, called with the host's `~/.aws` credentials. The state stays local, since nothing here exists outside this machine.

```bash
terraform fmt && terraform init && terraform validate && terraform plan && terraform apply
terraform apply -var assistant_provider=bedrock
terraform output -raw database_url                         # DATABASE_URL for the jobs on the host
docker exec heating-twin-app python -m app.harmonise_job   # the jobs run in the API container
```

The data directory of the repository is mounted into the API container, so the jobs read the collected data and write the models where the host sees them. A change to `app/`, `db/`, `web/` or a Dockerfile rebuilds its image on the next `terraform apply`. `terraform destroy` deletes the database volume too.

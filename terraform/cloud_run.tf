resource "google_cloud_run_v2_service" "backend_api" {
  name     = "ai-backend-api"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    containers {
      # In a real scenario, this would point to Artifact Registry
      # For demonstration, we assume the image is pushed there
      image = "us-docker.pkg.dev/cloudrun/container/hello"

      env {
        name  = "GPU_BACKEND_URL"
        value = "http://${google_compute_instance.gpu_backend.network_interface[0].network_ip}:5000/generate"
      }

      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
    }

    vpc_access {
      network_interfaces {
        network    = google_compute_network.vpc_network.id
        subnetwork = google_compute_subnetwork.subnet.id
      }
    }
  }

  depends_on = [google_project_service.run]
}

# Allow public access to the Cloud Run service
resource "google_cloud_run_v2_service_iam_member" "public_access" {
  project  = google_cloud_run_v2_service.backend_api.project
  location = google_cloud_run_v2_service.backend_api.location
  name     = google_cloud_run_v2_service.backend_api.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}

output "cloud_run_url" {
  value = google_cloud_run_v2_service.backend_api.uri
}
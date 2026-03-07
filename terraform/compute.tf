# Firewall rule to allow SSH and external backend traffic
resource "google_compute_firewall" "allow_external" {
  name    = "allow-external-traffic"
  network = google_compute_network.vpc_network.name

  allow {
    protocol = "tcp"
    ports    = ["22", "8080"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["ai-backend"]
}

# Firewall rule to allow internal GPU inference traffic
resource "google_compute_firewall" "allow_internal_gpu" {
  name    = "allow-internal-gpu-traffic"
  network = google_compute_network.vpc_network.name

  allow {
    protocol = "tcp"
    ports    = ["5000"]
  }

  source_ranges = ["10.0.0.0/24"]
  target_tags   = ["ai-backend"]
}

# GPU Inference Instance
resource "google_compute_instance" "gpu_backend" {
  name         = "gpu-inference-node"
  machine_type = "g2-standard-4" # L4 GPU VM
  zone         = var.zone

  tags = ["ai-backend"]

  boot_disk {
    initialize_params {
      image = "projects/ml-images/global/images/c0-deeplearning-common-cu113-v20230925-debian-11"
      size  = 200 # GB
      type  = "pd-ssd"
    }
  }

  guest_accelerator {
    type  = "nvidia-l4"
    count = 1
  }

  scheduling {
    on_host_maintenance = "TERMINATE"
    automatic_restart   = true
  }

  network_interface {
    subnetwork = google_compute_subnetwork.subnet.id
    access_config {
      # Ephemeral public IP
    }
  }

  metadata = {
    install-nvidia-driver = "True"
  }

  service_account {
    scopes = ["cloud-platform"]
  }

  depends_on = [google_project_service.compute]
}

output "gpu_instance_ip" {
  value = google_compute_instance.gpu_backend.network_interface[0].access_config[0].nat_ip
}

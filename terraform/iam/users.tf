# Dev infrastructure provider identity
resource "alicloud_ram_user" "terraform_dev" {
  name         = "terraform-dev"
  display_name = "Terraform Dev Engineer"
  comments     = ""

  lifecycle {
    prevent_destroy = true
  }
}

# Dev remote backend identity
resource "alicloud_ram_user" "terraform_backend_dev" {
  name         = "terraform-backend-dev"
  display_name = "Terraform Dev Backend"
  comments     = ""

  lifecycle {
    prevent_destroy = true
  }
}
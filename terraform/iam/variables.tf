variable "provider_sts" {
  description = "Temporary STS credentials for IAM provider"

  type = object({
    access_key_id     = string
    access_key_secret = string
    security_token    = string
  })

  sensitive = true
  ephemeral = true
}
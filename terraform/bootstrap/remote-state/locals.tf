locals {
  state_retention_days = {
    # key = value
    bootstrap = 180
    dev       = 30
    prod      = 365
  }

}
# KubeOps Puppet Desired-State Manifest
# Enforces baseline packages, config files, Docker state, and monitoring agent state.

node default {
  include kubeops_baseline
}

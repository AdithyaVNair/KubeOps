# Class: kubeops_baseline
# Desired-state enforcement for Ubuntu KubeOps nodes.
class kubeops_baseline {
  include kubeops_baseline::docker
  include kubeops_baseline::monitoring

  $required_packages = ['curl', 'git', 'ca-certificates', 'ufw']

  package { $required_packages:
    ensure => installed,
  }

  file { '/opt/kubeops':
    ensure => directory,
    owner  => 'ubuntu',
    group  => 'ubuntu',
    mode   => '0755',
  }

  # Enforce kernel sysctl desired state for Kubernetes networking
  file { '/etc/sysctl.d/99-kubernetes-cri.conf':
    ensure  => file,
    owner   => 'root',
    group   => 'root',
    mode    => '0644',
    content => "net.bridge.bridge-nf-call-iptables = 1\nnet.ipv4.ip_forward = 1\nnet.bridge.bridge-nf-call-ip6tables = 1\n",
  }
}

# Class: kubeops_baseline::docker
# Ensures Docker Engine package, daemon config, and service state remain compliant.
class kubeops_baseline::docker {
  package { 'docker.io':
    ensure => installed,
  }

  file { '/etc/docker':
    ensure => directory,
    mode   => '0755',
  }

  file { '/etc/docker/daemon.json':
    ensure  => file,
    mode    => '0644',
    content => "{\n  \"log-driver\": \"json-file\",\n  \"log-opts\": {\n    \"max-size\": \"10m\",\n    \"max-file\": \"3\"\n  },\n  \"exec-opts\": [\"native.cgroupdriver=systemd\"]\n}\n",
    require => File['/etc/docker'],
    notify  => Service['docker'],
  }

  service { 'docker':
    ensure  => running,
    enable  => true,
    require => Package['docker.io'],
  }
}

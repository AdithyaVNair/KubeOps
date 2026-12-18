# Class: kubeops_baseline::monitoring
# Ensures Nagios NRPE monitoring agent remains installed and running.
class kubeops_baseline::monitoring {
  package { ['nagios-nrpe-server', 'monitoring-plugins']:
    ensure => installed,
  }

  service { 'nagios-nrpe-server':
    ensure  => running,
    enable  => true,
    require => Package['nagios-nrpe-server'],
  }
}

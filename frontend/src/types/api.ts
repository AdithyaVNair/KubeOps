export type UserRole = 'ADMIN' | 'DEVOPS' | 'VIEWER';

export interface UserProfile {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface AuditLogEntry {
  id: number;
  username: string;
  action: string;
  resource_type: string;
  resource_id: string;
  status: 'SUCCESS' | 'FAILURE' | 'DENIED';
  details: Record<string, unknown>;
  ip_address: string | null;
  created_at: string;
}

export interface CloudInstance {
  id: number;
  instance_id: string;
  name: string;
  provider: string;
  instance_type: string;
  region: string;
  availability_zone: string;
  public_ip: string | null;
  private_ip: string | null;
  state: string;
  estimated_hourly_usd: string | null;
  updated_at: string;
}

export interface TerraformJob {
  id: number;
  operation: 'init' | 'plan' | 'apply' | 'destroy';
  workspace: string;
  status: 'PENDING' | 'RUNNING' | 'SUCCESS' | 'FAILED';
  started_by_username: string;
  started_at: string;
  completed_at: string | null;
  output_logs: string;
  error_details: string;
}

export interface TerraformPreflight {
  terraform_installed: boolean;
  aws_configured: boolean;
  cost_estimates_usd: Record<
    string,
    { hourly_usd: number; monthly_est_usd: number; free_tier_note: string }
  >;
}

export interface AnsiblePlaybookInfo {
  key: string;
  file: string;
  name: string;
  description: string;
}

export interface AnsibleJob {
  id: number;
  playbook_name: string;
  target_server: string;
  status: 'PENDING' | 'RUNNING' | 'SUCCESS' | 'FAILED';
  started_by_username: string;
  failed_tasks_count: number;
  duration_seconds: number | null;
  output_logs: string;
  started_at: string;
  completed_at: string | null;
}

export interface PuppetNodeRecord {
  id: number;
  certname: string;
  environment: string;
  status: 'COMPLIANT' | 'CHANGED' | 'FAILED' | 'UNKNOWN';
  failed_resources: number;
  is_connected: boolean;
  last_run_at: string | null;
  updated_at: string;
}

export interface DockerContainerItem {
  id: string;
  name: string;
  image: string;
  status: string;
  ports: Record<string, unknown>;
  created: string;
}

export interface DockerImageItem {
  id: string;
  tags: string[];
  size_mb: number;
}

export interface K8sNodeItem {
  name: string;
  status: string;
  roles: string[];
  kubelet_version: string;
}

export interface K8sDeploymentItem {
  name: string;
  namespace: string;
  replicas: number;
  ready_replicas: number;
  image: string;
}

export interface K8sPodItem {
  name: string;
  namespace: string;
  node_name: string;
  phase: string;
  restarts: number;
  pod_ip: string;
}

export interface K8sServiceItem {
  name: string;
  namespace: string;
  type: string;
  cluster_ip: string;
  ports: string;
}

export interface K8sOverviewResponse {
  k8s_available: boolean;
  error?: string;
  nodes: K8sNodeItem[];
  namespaces: { name: string; status: string }[];
  deployments: K8sDeploymentItem[];
  services: K8sServiceItem[];
  pods: K8sPodItem[];
}

export interface MonitoredHostItem {
  id: number;
  hostname: string;
  address: string;
  status: 'UP' | 'DOWN' | 'UNREACHABLE' | 'UNKNOWN';
  last_check: string | null;
  plugin_output: string;
}

export interface MonitoredServiceItem {
  id: number;
  host__hostname: string;
  service_name: string;
  status: 'OK' | 'WARNING' | 'CRITICAL' | 'UNKNOWN';
  last_check: string | null;
  plugin_output: string;
}

export interface RecoveryPolicyInfo {
  key: string;
  name: string;
  description: string;
}

export interface RecoveryActionItem {
  id: number;
  incident: number;
  policy_name: string;
  initiated_by_username: string;
  status: string;
  result_details: string;
  created_at: string;
}

export interface IncidentItem {
  id: number;
  title: string;
  source: string;
  target_resource: string;
  severity: 'WARNING' | 'CRITICAL';
  status: 'OPEN' | 'RECOVERING' | 'RESOLVED';
  detected_at: string;
  resolved_at: string | null;
  recovery_actions: RecoveryActionItem[];
}

export interface DashboardOverviewResponse {
  overview_cards: {
    total_ec2_instances: number;
    active_kubernetes_nodes: number | null;
    running_containers: number;
    active_deployments: number;
    healthy_services: number;
    critical_alerts: number;
    failed_automation_jobs: number;
  };
  integrations: {
    aws: 'configured' | 'unavailable';
    kubernetes: 'configured' | 'unavailable';
    nagios: 'configured' | 'unavailable';
    mysql: 'connected' | 'unavailable';
  };
  infrastructure_telemetry: {
    status: 'available' | 'unavailable';
    reason?: string;
    cpu_utilization_percent: number | null;
    memory_utilization_percent: number | null;
    disk_usage_percent: number | null;
  };
  monitoring_summary: {
    hosts_total: number;
    services_total: number;
    open_incidents: number;
  };
  recent_activity: AuditLogEntry[];
}

export type NavSection =
  | 'overview'
  | 'infrastructure'
  | 'terraform'
  | 'ansible'
  | 'puppet'
  | 'containers'
  | 'kubernetes'
  | 'monitoring'
  | 'recovery'
  | 'cicd'
  | 'audit-logs'
  | 'settings';
